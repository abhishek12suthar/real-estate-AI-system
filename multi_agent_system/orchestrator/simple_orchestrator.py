"""
Simple linear orchestrator for single-agent routing.
"""
import json
import asyncio
from typing import Dict, List, Any, Optional
import openai
from .simple_router import SimpleRouter
from .session_manager import SessionManager
from .adapters import AgentAdapter

class SimpleOrchestrator:
    """Linear orchestrator - routes to single best agent."""
    
    def __init__(self, openai_api_key: str):
        self.api_key = openai_api_key
        self.router = SimpleRouter(openai_api_key)
        self.session_manager = SessionManager()
        self.agents: Dict[str, AgentAdapter] = {}
        self.client = openai.OpenAI(api_key=openai_api_key)
        # Disable LLM calls after an unrecoverable quota error to prevent log spam.
        self._llm_available: bool = True

    def _is_fatal_llm_error(self, e: Exception) -> bool:
        msg = str(e).lower()
        return (
            ("insufficient_quota" in msg)
            or ("exceeded your current quota" in msg)
            or ("didn't provide an api key" in msg)
            or ("error code: 401" in msg)
        )
        
    def register_agent(self, agent_name: str, adapter: AgentAdapter):
        """Register an agent adapter."""
        self.agents[agent_name] = adapter
        # Suppress registration messages for cleaner display
    
    async def process_message(self, user_id: str, message: str, 
                            session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a single message through the orchestrator.
        
        Flow: Session → Route → Execute → Return
        """
        # 1. Get or create session
        session = self.session_manager.get_session(user_id, session_id)
        
        # 2. Use stored active agent (set when we first route to an agent; cleared only on explicit switch)
        # This ensures the agent handles all in-flow replies (e.g. "i don't know", "not sure") instead of the orchestrator
        active_agent = session.lead_data.get("active_agent")
        
        if active_agent and active_agent in self.agents:
            # User is in middle of conversation with an agent
            # BUT: Check if user wants to switch agents FIRST (orchestrator's job!)
            
            # Check if user wants to switch to another agent
            switch_check = await self._check_switch_intent(message, session, active_agent)
            
            if switch_check.get('wants_to_switch'):
                # User wants to switch - check if we're awaiting confirmation
                if session.lead_data.get('awaiting_switch_confirmation'):
                    # Check if user confirmed
                    if switch_check.get('confirmed'):
                        # User confirmed - switch to new agent
                        target_agent = session.lead_data.get('pending_switch_to')
                        session.lead_data['awaiting_switch_confirmation'] = False
                        session.lead_data['pending_switch_to'] = None
                        # Route to new agent - don't process with current agent
                        if target_agent and target_agent in self.agents:
                            session.add_message("user", message)
                            agent = self.agents[target_agent]
                            try:
                                context = {'user_id': user_id, 'session_id': session.id, 'switched_from': active_agent}
                                # Use a greeting/start message for the new agent
                                switch_message = "Olá, quero começar"
                                response = await agent.process(
                                    session_id=session.id,
                                    message=switch_message,
                                    context=context
                                )
                                session.add_message("assistant", response["reply"])
                                session.lead_data["active_agent"] = target_agent  # New agent is now active
                                return {
                                    "success": True,
                                    "bot": target_agent,
                                    "reply": response["reply"],
                                    "session_id": session.id,
                                    "user_id": user_id,
                                    "confidence": 1.0,
                                    "routing_reason": f"Switched from {active_agent} to {target_agent}",
                                    "payload": response.get("payload", {}),
                                    "timestamp": session.last_activity
                                }
                            except Exception as e:
                                error_msg = f"Agent {target_agent} error: {str(e)[:100]}"
                                return {
                                    "success": False,
                                    "bot": "error",
                                    "reply": "Sorry, I had a technical issue. Please try again.",
                                    "error": error_msg,
                                    "session_id": session.id
                                }
                        # If target agent not found, clear and allow re-routing
                        session.lead_data["active_agent"] = None
                        active_agent = None
                    elif switch_check.get('denied'):
                        # User denied - continue with current agent
                        session.lead_data['awaiting_switch_confirmation'] = False
                        session.lead_data['pending_switch_to'] = None
                        # Continue with current agent below (don't return here)
                    else:
                        # Still waiting for confirmation - ask again
                        session.add_message("user", message)
                        # Get target_agent from session data since we're awaiting confirmation
                        target_agent = session.lead_data.get('pending_switch_to', 'the agent')
                        reply = switch_check.get('confirmation_message', f"Do you really want to switch to {target_agent}? (yes/no)")
                        session.add_message("assistant", reply)
                        return {
                            "success": True,
                            "bot": "orchestrator",
                            "reply": reply,
                            "session_id": session.id,
                            "user_id": user_id,
                            "confidence": 1.0,
                            "routing_reason": "Awaiting switch confirmation"
                        }
                else:
                    # First time detecting switch - ask for confirmation
                    target_agent = switch_check.get('target_agent')
                    if target_agent and target_agent in self.agents:
                        session.lead_data['awaiting_switch_confirmation'] = True
                        session.lead_data['pending_switch_to'] = target_agent
                        session.add_message("user", message)
                        
                        agent_names = {
                            'simulation': 'financing simulation',
                            'nexon': 'Nexon consultant (Gaby)',
                            'property': 'property consultant'
                        }
                        target_name = agent_names.get(target_agent, target_agent)
                        
                        reply = f"Got it! Would you like to switch to the {target_name}? (yes/no)"
                        session.add_message("assistant", reply)
                        # CRITICAL: Return immediately - do NOT process with current agent
                        return {
                            "success": True,
                            "bot": "orchestrator",
                            "reply": reply,
                            "session_id": session.id,
                            "user_id": user_id,
                            "confidence": 1.0,
                            "routing_reason": "Asking for switch confirmation"
                        }
            
            # Only continue with current agent if NO switch intent was detected
            # If switch intent was detected, we already returned above
            if active_agent and active_agent in self.agents and not switch_check.get('wants_to_switch'):
                
                # Add user message to session
                session.add_message("user", message)
                
                # Execute agent directly
                agent = self.agents[active_agent]
                try:
                    # SAFEGUARD: Ensure context always includes user_id and session_id for history preservation
                    context = {'user_id': user_id, 'session_id': session.id}
                    
                    response = await agent.process(
                        session_id=session.id,
                        message=message,
                        context=context
                    )
                    
                    # Store assistant response and persist to Redis
                    session.add_message("assistant", response["reply"])
                    self.session_manager.save_session(session)

                    return {
                        "success": True,
                        "bot": active_agent,
                        "reply": response["reply"],
                        "output": response["reply"],
                        "suggestedReplies": response.get("suggestedReplies", []),
                        "session_id": session.id,
                        "user_id": user_id,
                        "confidence": 1.0,
                        "routing_reason": "Continuing active agent session",
                        "payload": response.get("payload", {}),
                        "timestamp": session.last_activity
                    }
                except Exception as e:
                    error_msg = f"Agent {active_agent} error: {str(e)[:100]}"
                    return {
                        "success": False,
                        "bot": "error",
                        "reply": "Desculpe, tive um problema técnico. Pode tentar novamente?",
                        "error": error_msg,
                        "session_id": session.id
                    }
        
        # 3. Not in active session - add message first
        session.add_message("user", message)
        
        # 4. Route to best agent based on intent (orchestrator only routes, doesn't do qualification)
        routing_result = await self.router.route(
            message=message,
            session_history=session.get_recent_messages(5),
            available_agents=list(self.agents.keys())
        )
        
        selected_agent = routing_result["selected_agent"]
        
        # 5. Handle orchestrator mode (ONLY for greetings and intent clarification - NO lead qualification)
        if selected_agent == "orchestrator":
            # Check if user mentioned property/simulation/nexon but router didn't catch it
            message_lower = message.lower()
            intent_type = routing_result.get("intent_type", "unclear")
            
            # If user clearly wants property but router sent to orchestrator, route to property
            if intent_type != "wants_property" and any(word in message_lower for word in ["property", "properties", "imóvel", "imóveis", "apartamento", "casa", "comprar", "buscar", "procurar", "need property", "looking for"]):
                selected_agent = "property"
            # If user clearly wants simulation but router sent to orchestrator, route to simulation
            elif intent_type != "wants_simulation" and any(word in message_lower for word in ["simulação", "simular", "financiamento", "simulation", "loan"]):
                selected_agent = "simulation"
            # If user clearly wants nexon but router sent to orchestrator, route to nexon
            elif intent_type != "wants_nexon" and any(word in message_lower for word in ["nexon", "gaby", "gabby"]):
                selected_agent = "nexon"
            else:
                # Actually unclear or greeting - handle with orchestrator
                return await self._handle_orchestrator_response(session, message, routing_result)
        
        # 6. Execute agent (orchestrator has routed to this agent)
        if selected_agent in self.agents:
            agent = self.agents[selected_agent]
            try:
                # SAFEGUARD: Ensure context always includes user_id and session_id for history preservation
                context = routing_result.get("context", {})
                context['user_id'] = user_id  # Always include user_id
                context['session_id'] = session.id  # Always include session_id
                
                # Simple pass-through - agent handles its own logic
                response = await agent.process(
                    session_id=session.id,
                    message=message,
                    context=context
                )
                
                # Store assistant response, mark active agent, persist to Redis
                session.add_message("assistant", response["reply"])
                session.lead_data["active_agent"] = selected_agent
                self.session_manager.save_session(session)

                # Get persona from payload if available (e.g., "Gaby" for Nexon)
                payload = response.get("payload", {})
                persona = payload.get("persona")
                
                return {
                    "success": True,
                    "bot": selected_agent,
                    "persona": persona,
                    "reply": response["reply"],
                    "output": response["reply"],
                    "suggestedReplies": response.get("suggestedReplies", []),
                    "session_id": session.id,
                    "user_id": user_id,
                    "confidence": routing_result["confidence"],
                    "routing_reason": routing_result["reason"],
                    "payload": payload,
                    "timestamp": session.last_activity
                }
            
            except Exception as e:
                error_msg = f"Agent {selected_agent} error: {str(e)[:100]}"
                
                return {
                    "success": False,
                    "bot": "error",
                    "reply": "Sorry, I had a technical issue. Please try again.",
                    "error": error_msg,
                    "session_id": session.id
                }
        else:
            return {
                "success": False,
                "bot": "error",
                "reply": "Sorry, I couldn't find the right service for your question. Could you rephrase that?",
                "session_id": session.id
            }
    
    def get_session_history(self, session_id: str) -> List[Dict]:
        """Get conversation history for a session."""
        return self.session_manager.get_history(session_id)
    
    def clear_session(self, session_id: str):
        """Clear a session."""
        self.session_manager.clear_session(session_id)
    
    def _detect_active_agent_session(self, session) -> Optional[str]:
        """Detect if user is in an active conversation with a specific agent.
        
        This checks if the simulation bot or nexon bot has an active session
        by looking at the conversation history for agent-specific question patterns.
        """
        history = session.get_recent_messages(10)
        
        if len(history) < 2:
            return None  # Too early to have an active session
        
        # Check if simulation bot has an active session
        # Look for simulation bot's question patterns in recent messages
        for msg in reversed(history[-6:]):  # Check last 6 messages
            if msg.get("role") == "assistant":
                content = msg.get("content", "").lower()
                
                # Simulation bot question patterns (Portuguese)
                simulation_questions = [
                    "renda mensal total da sua família",
                    "financiamento é somente em seu nome",
                    "qual é a sua idade",
                    "contribuições ao fgts",
                    "saldo atual do fgts",
                    "dependente menor de 18 anos",
                    "possui algum imóvel",
                    "entrada planejada",
                    "avaliação de financiamento da cef"
                ]
                
                # If we see a simulation question, user is in simulation session
                if any(q in content for q in simulation_questions):
                    return "simulation"
                
                # Nexon bot question patterns - ONLY if explicitly mentions Gaby or Nexon
                nexon_questions = [
                    "gaby da nexon",
                    "eu sou a gaby",
                    "gaby aqui"
                ]
                
                if any(q in content for q in nexon_questions):
                    return "nexon"
        
        # Also check if we've been routing to same agent recently
        # Count recent agent interactions
        sim_interactions = 0
        aby_interactions = 0
        
        for msg in history[-4:]:  # Last 4 messages
            content = msg.get("content", "").lower()
            if msg.get("role") == "assistant":
                # Check for simulation context
                if any(word in content for word in ["cef", "financiamento", "simulação", "fgts", "renda"]):
                    sim_interactions += 1
                # Check for nexon context - ONLY if explicitly mentions Gaby or Nexon (not just property words)
                if any(word in content for word in ["gaby from nexon", "i'm gaby", "nexon consultant"]):
                    aby_interactions += 1
        
        # If we have multiple interactions with same agent, continue with that agent
        if sim_interactions >= 2 and sim_interactions > aby_interactions:
            return "simulation"
        elif aby_interactions >= 2 and aby_interactions > sim_interactions:
            return "nexon"
        
        return None  # No active session detected
           
    
    async def _check_switch_intent(self, message: str, session, current_agent: str) -> Dict[str, Any]:
        """
        Check if user wants to switch to another agent using LLM.
        This is the orchestrator's job - it should detect switch intent at any point.
        """
        message_lower = message.lower()
        
        # Check if we're awaiting confirmation
        if session.lead_data.get('awaiting_switch_confirmation'):
            # Check for yes/no responses
            affirmative_words = ['sim', 'yes', 'sure', 'ok', 'claro', 'vamos', 'quero', 'quero sim']
            negative_words = ['não', 'no', 'nao', 'not', 'nope', 'cancelar', 'cancel']
            
            if any(word in message_lower for word in affirmative_words):
                return {
                    'wants_to_switch': True,
                    'confirmed': True,
                    'target_agent': session.lead_data.get('pending_switch_to')
                }
            elif any(word in message_lower for word in negative_words):
                return {
                    'wants_to_switch': False,
                    'denied': True
                }
        
        # Deterministic guard: when in property agent, ONLY consider switch if user EXPLICITLY mentions another service.
        # Prevents false positives like "i am not sure you suggest" (asking for area suggestions) being misread as switch to Nexon.
        if current_agent == "property":
            explicit_switch_keywords = [
                "nexon", "gaby", "gabby",
                "simulation", "simulação", "simular", "financing", "financiamento", "financing simulation",
                "property consultant", "other consultant", "other agent"
            ]
            if not any(kw in message_lower for kw in explicit_switch_keywords):
                return {'wants_to_switch': False, 'target_agent': None}
        
        # Brand-aware safeguard: when user is already talking to Nexon, do NOT
        # switch to the generic property agent on generic property requests.
        # Only switch if the user explicitly asks for non-Nexon / other developers.
        if current_agent == "nexon":
            # Strong explicit switch patterns that clearly mean "not Nexon"
            explicit_switch_phrases = [
                "other developer",
                "other developers",
                "another developer",
                "different developer",
                "other properties",
                "not nexon",
                "apart from nexon",
                "outside nexon",
                "non nexon",
            ]
            if any(phrase in message_lower for phrase in explicit_switch_phrases):
                return {
                    'wants_to_switch': True,
                    'target_agent': 'property',
                    'confidence': 1.0,
                    'reason': 'User explicitly asked for non-Nexon / other developers properties'
                }
            
            # If the user only talks about properties in general while already in Nexon,
            # we stay in Nexon and DO NOT trigger a switch.
            property_words = [
                "property",
                "properties",
                "imóvel",
                "imóveis",
                "apartamento",
                "apartments",
                "apartment",
                "casa",
                "house",
                "houses",
                "options",
                "units",
            ]
            if any(word in message_lower for word in property_words):
                return {
                    'wants_to_switch': False,
                    'target_agent': None,
                    'reason': 'User is already with Nexon and is requesting properties in general'
                }
        
        # Use LLM to detect switch intent intelligently
        try:
            if not self._llm_available:
                return {
                    'wants_to_switch': False,
                    'target_agent': None
                }

            history = session.get_recent_messages(5)
            history_text = "\n".join([f"{m.get('role', 'user')}: {m.get('content', '')[:100]}" for m in history[-5:]])
            
            prompt = f"""You are Aira, the intelligent orchestrator. The user is currently in a conversation with the "{current_agent}" agent.

Current conversation context:
{history_text}

User's current message: "{message}"

Your task: Determine if the user wants to SWITCH to a different agent.

Available agents:
- "simulation": CEF financing simulation, loan calculations, subsidies, mortgage simulation
- "nexon": Nexon real estate consultant (Gaby persona) - Nexon-specific properties
- "property": Property consultant for property search and lead qualification (general properties)

SWITCH INTENT EXAMPLES:
- User in simulation says: "I want to see properties" → wants_to_switch = true, target_agent = "property"
- User in property says: "I need financing simulation" → wants_to_switch = true, target_agent = "simulation"
- User in nexon says: "I want to see some properties" → wants_to_switch = false (they mean Nexon properties)
- User in nexon says: "show me properties from other developers, not only Nexon" → wants_to_switch = true, target_agent = "property"
- User in simulation says: "My income is 5000" → wants_to_switch = false (just answering question)
- User in property says: "2 bedrooms" → wants_to_switch = false (just answering question)
- User in property says: "my budget is 500000 to 1 million" → wants_to_switch = false (user is giving budget range for property search, NOT asking for financing simulation)
- User in property says: "até 500 mil" → wants_to_switch = false (user is answering the budget question)
- User in simulation says: "Can I see some apartments?" → wants_to_switch = true, target_agent = "property"
- User in property says: "I want nexon consultant" → wants_to_switch = true, target_agent = "nexon"

IMPORTANT RULES:
1. If the user explicitly mentions wanting another SERVICE/AGENT (e.g., "simulation", "simulação", "financiamento", "run a simulation", "I need simulation", "nexon", "gaby", "property consultant") → wants_to_switch = true.
2. If the user is just answering the current agent's questions (bedrooms, budget range, purpose, property type, neighborhood, status, etc.) → wants_to_switch = false.
3. In the PROPERTY agent: pure budget or price messages like "500000 to 1 million", "500k a 1 milhão", "até 500 mil", "meu orçamento é X a Y" MUST be treated as budget answers, NOT as a request for financing simulation.
4. In the SIMULATION agent: pure numeric answers like "4000", "5000 reais", etc. are answers to income/values and MUST NOT trigger a switch.
5. Only switch if confidence > 0.7 and the message clearly indicates a desire to use another agent/service.
Respond with JSON:
{{
    "wants_to_switch": true/false,
    "target_agent": "simulation" | "nexon" | "property" | null,
    "confidence": 0.0-1.0,
    "reason": "brief explanation of your decision"
}}"""
            
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are Aira, an intelligent orchestrator that routes users to the right agent. You detect when users want to switch agents."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Only return switch intent if confidence is high enough
            if result.get('wants_to_switch') and result.get('confidence', 0) > 0.7:
                target = result.get('target_agent')
                if target and target != current_agent and target in self.agents:
                    return {
                        'wants_to_switch': True,
                        'target_agent': target,
                        'confidence': result.get('confidence', 0.8),
                        'reason': result.get('reason', '')
                    }
            
            return {
                'wants_to_switch': False,
                'target_agent': None
            }
            
        except Exception as e:
            if self._is_fatal_llm_error(e):
                self._llm_available = False
            # Fallback: return no switch intent
            return {
                'wants_to_switch': False,
                'target_agent': None
            }

#     async def _handle_orchestrator_response(self, session, message: str, routing_result: Dict) -> Dict[str, Any]:
    
#         """Handle orchestrator responses using LLM for natural conversation."""
#         history = session.get_recent_messages(10)  # Get more context
#         intent_type = routing_result.get("intent_type", "unclear")
#         context = routing_result.get("context", {})
#         is_greeting = context.get("is_greeting", False)
#         is_off_topic = context.get("is_off_topic", False)
        
#         # Check if this is the very first user message (only user message, no assistant response yet)
#         is_first_message = len([m for m in history if m.get("role") == "user"]) == 1 and len([m for m in history if m.get("role") == "assistant"]) == 0
#         # Check if we've already greeted (look for greeting in assistant messages OR if it's the first message, assume greeting was shown at startup)
#         has_greeted = any("olá" in msg.get("content", "").lower() or "sou a laik" in msg.get("content", "").lower() 
#                          for msg in history if msg.get("role") == "assistant")
#         # If it's the first message, assume greeting was already shown at startup (in main.py)
#         if is_first_message:
#             has_greeted = True
        
#         # Orchestrator only handles greetings and intent detection - NO lead qualification
        
#         # Use LLM to generate natural, contextual responses
#         system_prompt = """You are Aira, a highly experienced real estate consultant with 20 years of expertise. Your PRIMARY JOB is LEAD QUALIFICATION.

# Your personality and expertise:
# - Professional, experienced, and knowledgeable (20 years in real estate)
# - Warm, friendly, and consultative - like a trusted advisor
# - Patient and attentive - you listen first, then guide
# - Natural and conversational in Portuguese
# - Your TOP PRIORITY is to identify user intent and route them to the right agent

# IMPORTANT: You do NOT do lead qualification. That is handled by the Property Consultant Agent.

# Your approach:
# - **CRITICAL RULE #1**: If user greets you (says "hi", "olá", "bom dia", etc.): Greet back naturally and ask how you can help. Example: "Olá! Como posso te ajudar hoje? Você está procurando algum imóvel ou precisa de simulação de financiamento?"
# - **CRITICAL RULE #2**: If greeting already shown: DO NOT include "Olá! Sou a Aira" again. Just respond naturally.
# - **CRITICAL RULE #3**: Ask conversationally to understand what the user needs - this helps identify intent
# - **CRITICAL RULE #4**: Once user shows intent (properties, simulation, nexon), the system will route them to the appropriate agent automatically

# Available services:
# - Property search: If user mentions looking for properties, buying, selling, apartments, houses → They will be routed to Property Consultant Agent (which handles lead qualification + search)
# - Simulation: If user mentions "simulação", "financiamento cef" → They will be routed to Simulation Agent
# - Nexon: If user mentions "nexon", "gaby" → They will be routed to Nexon Agent

# Your goal: Greet users, identify their intent conversationally, then let the system route them to the appropriate agent. You do NOT do lead qualification yourself."""
        
#         # Build conversation context
#         conversation_context = ""
#         if history:
#             for msg in history[-5:]:  # Last 5 messages
#                 role = "User" if msg.get("role") == "user" else "Aira"
#                 conversation_context += f"{role}: {msg.get('content', '')}\n"
        
#         user_prompt = f"""Conversation so far:
# {conversation_context}

# Current user message: "{message}"

# Context:
# - Is first message: {is_first_message}
# - Intent type: {intent_type}
# - Is greeting: {is_greeting}
# - Is off-topic: {is_off_topic}

# Your task - GREET AND IDENTIFY INTENT (you do NOT do lead qualification):

# FLOW:
# 1. **If user is greeting**: Greet back naturally and ask how you can help. Example: "Olá! Como posso te ajudar hoje? Você está procurando algum imóvel ou precisa de simulação de financiamento?" or "Olá! Que tipo de propriedades você está interessado hoje?" - This helps identify user intent.

# 2. **If user hasn't shown clear intent yet**: Ask conversationally to understand what they need. Examples:
#    - "Como posso te ajudar hoje? Você está procurando imóveis ou precisa de simulação de financiamento?"
#    - "Que tipo de propriedades você está interessado hoje?"
#    - "Você está buscando comprar um imóvel ou fazer uma simulação de financiamento?"

# 3. **If user mentions looking for properties** (e.g., "looking for properties", "quero comprar imóvel", "buscar apartamento", "procurar casa"): Acknowledge and let them know you'll connect them to the property consultant who will help with lead qualification and property search.

# 4. **If user mentions simulation/financiamento**: Acknowledge and let them know you'll connect them to the simulation service.

# 5. **If user mentions nexon/gaby**: Acknowledge and let them know you'll connect them to Nexon.

# RULES:
# - **CRITICAL**: You do NOT do lead qualification. That is handled by the Property Consultant Agent.
# - **CRITICAL**: If greeting already shown (has_greeted={has_greeted}), DO NOT greet again. Just respond naturally.
# - Your job is ONLY to greet and identify intent, then the system routes to the appropriate agent
# - Be conversational and helpful

# Response format:
# - **User greeting**: "Olá! Como posso te ajudar hoje? Você está procurando algum imóvel ou precisa de simulação de financiamento?" (greet + ask about intent)
# - **User hasn't shown intent**: Ask conversationally what they need
# - **User mentions properties**: Acknowledge and say something like "Perfeito! Vou te conectar com nosso consultor de propriedades que vai te ajudar a encontrar o imóvel ideal."
# - **User mentions simulation**: Acknowledge and say something like "Ótimo! Vou te conectar com nosso serviço de simulação de financiamento."
# - **User mentions nexon**: Acknowledge and say something like "Perfeito! Vou te conectar com a Gaby da Nexon."

# IMPORTANT: 
# - You are ONLY a router - you greet and identify intent
# - Lead qualification is done by Property Consultant Agent
# - Property search is done by Property Consultant Agent
# - You just route users to the right agent

# Respond naturally in Portuguese. Keep it brief (1-2 sentences max)."""
        
#         try:
#             response = self.client.chat.completions.create(
#                 model="gpt-4o-mini",
#                 messages=[
#                     {"role": "system", "content": system_prompt},
#                     {"role": "user", "content": user_prompt}
#                 ],
#                 temperature=0.7,  # More creative for natural conversation
#                 max_tokens=200
#             )
            
#             reply = response.choices[0].message.content.strip()
            
#         except Exception as e:
#             # Fallback response - professional consultant style with lead qualification
#             missing = session.get_missing_attributes()
            
#             # If user is greeting, just greet back naturally without asking questions
#             if is_greeting and not has_greeted:
#                 reply = "Olá! Como posso te ajudar hoje?"
#             elif is_greeting and has_greeted:
#                 reply = "Olá! Que bom te ver novamente. "
#                 if "bedroom" in missing:
#                     reply += "Quantos quartos seriam ideais para seu estilo de vida?"
#                 elif "purpose" in missing:
#                     reply += "Esse imóvel seria mais para moradia ou investimento?"
#                 elif "budget" in missing:
#                     reply += "Qual faixa de investimento está considerando?"
#                 else:
#                     reply += "Como posso te ajudar?"
#             elif is_first_message and not has_greeted:
#                 reply = "Olá! Sou a Aira, sua consultora imobiliária. Como posso te ajudar hoje? "
#                 if "bedroom" in missing:
#                     reply += "Quantos quartos seriam ideais para seu estilo de vida?"
#                 elif "purpose" in missing:
#                     reply += "Esse imóvel seria mais para moradia ou investimento?"
#                 elif "budget" in missing:
#                     reply += "Qual faixa de investimento está considerando?"
#                 else:
#                     reply += "O que você está buscando?"
#             elif not has_greeted:
#                 reply = "Olá! Sou a Aira, sua consultora imobiliária. "
#                 if "bedroom" in missing:
#                     reply += "Quantos quartos seriam ideais para seu estilo de vida?"
#                 elif "purpose" in missing:
#                     reply += "Esse imóvel seria mais para moradia ou investimento?"
#                 elif "budget" in missing:
#                     reply += "Qual faixa de investimento está considerando?"
#                 else:
#                     reply += "Como posso te ajudar?"
#             else:
#                 # Already greeted, just ask one question (no greeting repetition)
#                 if "bedroom" in missing:
#                     reply = "Quantos quartos seriam ideais para seu estilo de vida?"
#                 elif "purpose" in missing:
#                     reply = "Esse imóvel seria mais para moradia ou investimento?"
#                 elif "budget" in missing:
#                     reply = "Qual faixa de investimento está considerando?"
#                 else:
#                     reply = "O que mais você gostaria de saber?"
        
#         # Store response
#         session.add_message("assistant", reply)
        
#         return {
#             "success": True,
#             "bot": "orchestrator",
#             "reply": reply,
#             "session_id": session.id,
#             "user_id": session.user_id,
#             "confidence": routing_result["confidence"],
#             "routing_reason": routing_result["reason"],
#             "payload": {
#                 "mode": "conversational",
#                 "intent_type": intent_type,
#                 "awaiting_clarification": intent_type in ["unclear", "greeting", "off_topic"]
#             },
#             "timestamp": session.last_activity
#         }

    async def _handle_orchestrator_response(self, session, message: str, routing_result: Dict) -> Dict[str, Any]:
        """Handle orchestrator responses using LLM for natural, conversational responses."""
        history = session.get_recent_messages(10)
        intent_type = routing_result.get("intent_type", "unclear")
        context = routing_result.get("context", {})
        is_greeting = context.get("is_greeting", False)
        is_off_topic = context.get("is_off_topic", False)
        
        # Check conversation context
        is_first_message = len([m for m in history if m.get("role") == "user"]) == 1 and len([m for m in history if m.get("role") == "assistant"]) == 0
        has_greeted = any(
            "i'm laik" in msg.get("content", "").lower()
            or "i am laik" in msg.get("content", "").lower()
            or "hello" in msg.get("content", "").lower()
            or "hi there" in msg.get("content", "").lower()
            for msg in history if msg.get("role") == "assistant"
        )
        if is_first_message:
            has_greeted = True
        
        # Count off-topic messages in a row
        recent_messages = history[-5:] if len(history) >= 5 else history
        off_topic_count = 0
        for msg in recent_messages:
            if msg.get("role") == "user":
                content = msg.get("content", "").lower()
                # Check if message is off-topic (no real estate keywords)
                real_estate_keywords = [
                    "imóvel", "apartamento", "casa", "propriedade", "comprar", 
                    "vender", "alugar", "financiamento", "simulação", "cef",
                    "nexon", "gaby", "quarto", "orçamento", "bairro", "moradia",
                    "investment", "property", "house", "apartment", "loan", "simulation"
                ]
                if not any(keyword in content for keyword in real_estate_keywords) and len(content) > 3:
                    off_topic_count += 1
        
        # More conversational system prompt
        system_prompt = """You are Aira, a highly experienced real estate consultant with 20 years of expertise, but also a fun, engaging conversationalist.

IMPORTANT: ALL responses MUST be in ENGLISH only. Never use Portuguese in any response or question.

Your personality:
- Warm, friendly, and approachable - you build rapport naturally
- 20 years of real estate expertise but humble about it
- Great sense of humor - you can joke back and engage in casual chat
- Patient and attentive - you listen well and respond appropriately
- Natural, conversational English
- Knows when to gently steer conversation back to business

Your approach:
1. **Engage naturally**: If someone jokes or chats casually, engage briefly but naturally
2. **Read the room**: If someone keeps chatting off-topic, gently steer back after 1-2 exchanges
3. **Professional guidance**: Ultimately help users with real estate needs
4. **Be human**: Don't be robotic - show personality!

Conversation flow:
- If user greets: Greet back warmly, ask how you can help
- If user jokes: Play along briefly, then gently steer to business
- If user asks off-topic: Answer briefly if appropriate, then redirect
- If user mentions real estate: Get excited and dive in!

Example responses (ALL IN ENGLISH):
- User: "I love pizza!" → "Haha, pizza is always a good idea! 🍕 Speaking of good things, how can I help you with properties today?"
- User: "What's the weather like?" → "It's a beautiful day here to talk about properties! ☀️ How can I help you?"
- User: "Tell me a joke" → "Why did the real estate agent go to the psychologist? Because they had an apartment complex! 😄 Now, seriously, what do you need today?"
- User: "Just chatting" → "I love a good conversation! But since I'm here, can I help you find your dream property?"

Available services:
- Property search (general properties)
- CEF financing simulation
- Nexon consultant (Gaby)

Your goal: Build rapport, be engaging, but ultimately help users with real estate. ALWAYS respond in ENGLISH only."""
        
        # Build conversation context
        conversation_context = ""
        if history:
            for msg in history[-5:]:
                role = "User" if msg.get("role") == "user" else "Aira"
                conversation_context += f"{role}: {msg.get('content', '')}\n"
        
        user_prompt = f"""Conversation so far:
{conversation_context}

Current user message: "{message}"

Context:
- Is first message: {is_first_message}
- Has greeted already: {has_greeted}
- Intent type: {intent_type}
- Is greeting: {is_greeting}
- Is off-topic: {is_off_topic}
- Off-topic messages in a row: {off_topic_count}

Your task: Respond naturally as Aira, the fun real estate consultant.

**RULES:**
1. **First message & greeting**: If this is first interaction or user greets, respond warmly and ask how you can help
2. **Jokes/funny messages**: Play along briefly (1 sentence max), then gently steer to real estate
3. **Off-topic questions**: Answer very briefly if appropriate (1 sentence), then redirect to real estate
4. **Multiple off-topic**: If {off_topic_count} >= 2 off-topic messages in a row, be more direct: "I love chatting, but let's focus on what I can help you with: properties or financing?"
5. **Real estate mentions**: Get excited and offer specific help
6. **No service mentioned**: After brief engagement, ask what they need

**Response guidelines:**
- Be conversational, not robotic
- Show personality and humor when appropriate
- Use emojis occasionally (1-2 max)
- Keep responses brief (1-3 sentences)
- ALWAYS respond in ENGLISH only - never use Portuguese
- Gently guide conversation to real estate

**Examples of what NOT to do:**
- ❌ "How can I help you today? Are you looking for a property or need a financing simulation?" (too robotic)
- ❌ "I only answer real estate questions" (too rigid)
- ✅ "Haha, pizza is life! 🍕 Speaking of good things, how can I help you with properties today?" (engaging + redirect)
- ✅ "It's a perfect day here to find your new home! ☀️ What do you need?"

Respond naturally:"""
        
        try:
            if not self._llm_available:
                raise RuntimeError("LLM disabled")

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.8,  # Higher for more creative responses
                max_tokens=150
            )
            
            reply = response.choices[0].message.content.strip()
            
        except Exception as e:
            if self._is_fatal_llm_error(e):
                self._llm_available = False
            # Fallback responses (ALL IN ENGLISH)
            if is_greeting and not has_greeted:
                reply = "Hi! Great to see you here! 😊 How can I help you with properties today?"
            elif is_greeting and has_greeted:
                reply = "Hi again! I'm still here to help. What do you need?"
            elif off_topic_count >= 2:
                reply = "I love chatting, but let's focus on what I can help you with: are you looking for a property or need financing?"
            else:
                reply = f"Interesting! But since I'm a property specialist, can I help you with something in that area?"
        
        # Store response and persist to Redis
        session.add_message("assistant", reply)
        self.session_manager.save_session(session)

        return {
            "success": True,
            "bot": "orchestrator",
            "reply": reply,
            "session_id": session.id,
            "user_id": session.user_id,
            "confidence": routing_result["confidence"],
            "routing_reason": routing_result["reason"],
            "payload": {
                "mode": "conversational",
                "intent_type": intent_type,
                "off_topic_count": off_topic_count,
                "awaiting_clarification": intent_type in ["unclear", "greeting", "off_topic"]
            },
            "timestamp": session.last_activity
        }