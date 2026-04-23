# """
# Simple router using OpenAI for single-agent selection.
# """
# import json
# import openai
# from typing import Dict, List, Any


# class SimpleRouter:
#     """Router that selects ONE best agent for a message."""
    
#     def __init__(self, openai_api_key: str):
#         self.client = openai.OpenAI(api_key=openai_api_key)
#         self.model = "gpt-4o-mini"
    
#     async def route(self, message: str, session_history: List[Dict], 
#                    available_agents: List[str]) -> Dict[str, Any]:
#         """Select the best single agent using LLM-based intent detection."""
        
#         # Build prompt with agent descriptions
#         agent_descriptions = self._get_agent_descriptions(available_agents)
        
#         prompt = f"""You are Aira, an intelligent conversational router. Analyze the user's message and conversation context to determine the best action.

# Available agents:
# {agent_descriptions}

# Recent conversation:
# {self._format_history(session_history)}

# User message: "{message}"

# Your task is to classify the user's intent and decide what to do:

# INTENT TYPES:
# 1. **greeting** - User is greeting, saying hello, being polite (e.g., "oi", "olá", "bom dia", "tudo bem?")
# 2. **off_topic** - User asks irrelevant questions, small talk, or topics not related to services (e.g., "qual o tempo?", "como você está?", random questions)
# 3. **ready_to_route** - User clearly wants a specific service:
#    - "simulation" - Financing, loans, CEF simulation, mortgage calculations
#    - "nexon" - Real estate, property search, buying/selling apartments/houses
# 4. **unclear** - User needs help but intent is not clear yet

# RULES:
# - For "greeting" or "off_topic": select "orchestrator" to respond naturally and guide conversation
# - For "ready_to_route": select the appropriate agent ("simulation" or "nexon") with high confidence (>0.8)
# - For "unclear": select "orchestrator" to ask clarifying questions
# - Be conversational and human-like - don't route immediately on greetings

# Respond with JSON: {{
#   "intent_type": "greeting" | "off_topic" | "ready_to_route" | "unclear",
#   "selected_agent": "orchestrator" | "simulation" | "nexon",
#   "confidence": 0.0-1.0,
#   "reason": "brief explanation of your decision",
#   "context": {{
#     "is_greeting": true/false,
#     "is_off_topic": true/false,
#     "needs_clarification": true/false
#   }}
# }}"""
        
#         try:
#             response = self.client.chat.completions.create(
#                 model=self.model,
#                 messages=[{"role": "user", "content": prompt}],
#                 temperature=0.1,
#                 response_format={"type": "json_object"}
#             )
            
#             result = json.loads(response.choices[0].message.content)
            
#             # Validate agent exists
#             selected_agent = result.get("selected_agent", "orchestrator")
#             if selected_agent not in available_agents:
#                 # If selected agent doesn't exist, use orchestrator
#                 selected_agent = "orchestrator"
#                 result["selected_agent"] = selected_agent
#                 result["intent_type"] = result.get("intent_type", "unclear")
            
#             # Ensure all required fields exist
#             result.setdefault("confidence", 0.7)
#             result.setdefault("reason", "LLM router decision")
#             result.setdefault("intent_type", "unclear")
#             result.setdefault("context", {})
            
#             return result
            
#         except Exception as e:
#             print(f"Router error: {e}")
#             return self._fallback_route(message, available_agents)
    
#     def _get_agent_descriptions(self, agents: List[str]) -> str:
#         """Get descriptions for available agents."""
#         descriptions = {
#             "simulation": "Financing simulation - handles loan calculations, rates, mortgage simulations",
#             "nexon": "Real estate consultant - property matching, lead qualification, Nexon specialist",
#             "property": "Property consultant - property search and recommendations",
#             "orchestrator": "General assistant - greetings, questions, information about services"
#         }
#
#         return "\n".join([f"- {agent}: {descriptions.get(agent, 'General assistant')}"
#                          for agent in agents])
    
#     def _format_history(self, history: List[Dict]) -> str:
#         """Format conversation history."""
#         if not history:
#             return "No recent conversation."
#
#         formatted = []
#         for msg in history[-3:]:  # Last 3 messages
#             role = "User" if msg.get("role") == "user" else "Assistant"
#             content = msg.get("content", "")[:100]
#             formatted.append(f"{role}: {content}")
        
#         return "\n".join(formatted)
    
#     def _fallback_route(self, message: str, available_agents: List[str]) -> Dict[str, Any]:
#         """Keyword-based fallback routing."""
#         message_lower = message.lower()
        
#         # Simulation keywords (Portuguese and English)
#         simulation_keywords = [
#             "simulação", "simular", "financiamento", "empréstimo", "calcular",
#             "crédito", "cef", "taxa", "juros", "parcela", "subsídio",
#             "simulate", "simulation", "loan", "finance", "financing", 
#             "credit", "interest rate", "installment", "subsidy"
#         ]
        
#         # Nexon keywords (Portuguese and English)
#         nexon_keywords = [
#             "nexon", "gaby", "gabby", "consultor", "imobiliária", "imóvel",
#             "apartamento", "casa", "propriedade", "comprar", "vender",
#             "consultant", "broker", "real estate", "property", "apartment",
#             "house", "buy", "sell"
#         ]
        
#         # Count matches
#         sim_score = sum(1 for kw in simulation_keywords if kw in message_lower)
#         aby_score = sum(1 for kw in nexon_keywords if kw in message_lower)
        
#         # Priority rules
#         if sim_score > aby_score:
#             agent = "simulation" if "simulation" in available_agents else available_agents[0]
#             reason = f"Financing keywords detected ({sim_score} matches)"
#         elif aby_score > sim_score:
#             agent = "nexon" if "nexon" in available_agents else available_agents[0]
#             reason = f"Nexon/consultant keywords detected ({aby_score} matches)"
#         else:
#             # Default to orchestrator for unclear intent
#             agent = "orchestrator" if "orchestrator" in available_agents else (available_agents[0] if available_agents else "simulation")
#             reason = "Default fallback - no clear keywords, routing to orchestrator"
        
#         return {
#             "selected_agent": agent,
#             "confidence": 0.7,
#             "reason": reason,
#             "context": {}
#         }


"""
Simple router using OpenAI for single-agent selection.
"""
import json
import openai
from typing import Dict, List, Any


class SimpleRouter:
    """Router that selects ONE best agent for a message."""
    
    def __init__(self, openai_api_key: str):
        self.client = openai.OpenAI(api_key=openai_api_key)
        self.model = "gpt-4o-mini"
        # If the OpenAI key is out of quota / unavailable, disable LLM routing and
        # rely on the keyword fallback to avoid noisy repeated errors.
        self._llm_available: bool = True

    def _is_fatal_llm_error(self, e: Exception) -> bool:
        msg = str(e).lower()
        return (
            ("insufficient_quota" in msg)
            or ("exceeded your current quota" in msg)
            or ("didn't provide an api key" in msg)
            or ("error code: 401" in msg)
        )
    
    async def route(self, message: str, session_history: List[Dict], 
                   available_agents: List[str]) -> Dict[str, Any]:
        """Select the best single agent using LLM-based intent detection."""
        if not self._llm_available:
            return self._fallback_route(message, available_agents)
        
        # Build prompt with agent descriptions
        agent_descriptions = self._get_agent_descriptions(available_agents)
        
#         prompt = f"""You are Aira, an intelligent conversational router. Analyze the user's message and conversation context to determine the best action.

# Available agents:
# {agent_descriptions}

# Recent conversation:
# {self._format_history(session_history)}

# User message: "{message}"

# Your task is to analyze the user's intent and route them to the appropriate agent:

# INTENT TYPES:
# 1. **greeting** - User is ONLY greeting, saying hello, being polite WITHOUT mentioning any service (e.g., "oi", "olá", "bom dia", "tudo bem?", "hi", "hello")
# 2. **off_topic** - User asks irrelevant questions, small talk, or topics not related to services
# 3. **wants_property** - User wants to search/buy properties. Keywords: "property", "properties", "imóvel", "imóveis", "apartamento", "casa", "comprar", "buscar", "procurar", "need property", "looking for", "quero comprar", "buscar imóvel"
# 4. **wants_simulation** - User wants financing simulation. Keywords: "simulação", "financiamento", "simular", "cef", "simulation", "loan"
# 5. **wants_nexon** - User wants Nexon service. Keywords: "nexon", "gaby", "gabby"
# 6. **unclear** - User needs help but intent is not clear yet

# ROUTING RULES:
# - **CRITICAL**: If user mentions property-related words (property, properties, imóvel, apartamento, casa, comprar, buscar) → route to "property" IMMEDIATELY
# - If user mentions simulation/financing words → route to "simulation" IMMEDIATELY
# - If user mentions nexon/gaby → route to "nexon" IMMEDIATELY
# - If user ONLY greets (no service mentioned) → route to "orchestrator"
# - If unclear → route to "orchestrator"

# EXAMPLES:
# - "hi i need property" → intent: "wants_property" → route to "property" ✅
# - "hi i need some properties" → intent: "wants_property" → route to "property" ✅
# - "Apartamento" → intent: "wants_property" → route to "property" ✅
# - "hello" → intent: "greeting" → route to "orchestrator"
# - "quero comprar apartamento" → intent: "wants_property" → route to "property" ✅
# - "simulação financiamento" → intent: "wants_simulation" → route to "simulation"
# - "gaby" → intent: "wants_nexon" → route to "nexon"

# Respond with JSON: {{
#   "intent_type": "greeting" | "off_topic" | "wants_property" | "wants_simulation" | "wants_nexon" | "unclear",
#   "selected_agent": "orchestrator" | "simulation" | "nexon" | "property",
#   "confidence": 0.0-1.0,
#   "reason": "brief explanation of your decision",
#   "context": {{
#     "is_greeting": true/false,
#     "is_off_topic": true/false,
#     "needs_clarification": true/false
#   }}
# }}"""
        prompt = f"""You are Aira, an intelligent conversational router. Analyze the user's message to understand intent.

Available agents:
{agent_descriptions}

Recent conversation:
{self._format_history(session_history)}

User message: "{message}"

Your task is to analyze the user's intent:

INTENT ANALYSIS:
1. **casual_chat** - User is joking, chatting casually, making small talk, being funny (e.g., "I love pizza", "tell me a joke", "how are you?", funny comments)
2. **greeting** - Simple hello without specific request
3. **off_topic** - Asking about unrelated topics (weather, news, etc.)
4. **wants_property** - User wants property/search related help
5. **wants_simulation** - User wants financing simulation
6. **wants_nexon** - User wants Nexon service
7. **unclear** - Not clear what user wants

SPECIAL RULES FOR CASUAL CHAT:
- If user is joking/being funny: intent = "casual_chat"
- If user makes small talk: intent = "casual_chat" 
- If user mentions real estate in a funny way: still route to appropriate agent

ROUTING RULES:
- **casual_chat**, **greeting**, **off_topic**, **unclear** → route to "orchestrator" (Aira handles conversation)
- **wants_property** → route to "property" immediately
- **wants_simulation** → route to "simulation" immediately  
- **wants_nexon** → route to "nexon" immediately

EXAMPLES:
- "I love pizza" → intent: "casual_chat" → route to "orchestrator"
- "hi i need property" → intent: "wants_property" → route to "property"
- "just joking around" → intent: "casual_chat" → route to "orchestrator"
- "apartamento" → intent: "wants_property" → route to "property"

Respond with JSON: {{
  "intent_type": "casual_chat" | "greeting" | "off_topic" | "wants_property" | "wants_simulation" | "wants_nexon" | "unclear",
  "selected_agent": "orchestrator" | "simulation" | "nexon" | "property",
  "confidence": 0.0-1.0,
  "reason": "brief explanation",
  "context": {{
    "is_greeting": true/false,
    "is_off_topic": true/false,
    "is_casual_chat": true/false,
    "needs_clarification": true/false
  }}
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Map intent_type to selected_agent if not explicitly set
            intent_type = result.get("intent_type", "unclear")
            selected_agent = result.get("selected_agent", "orchestrator")
            
            # If intent is clear but agent not set, map intent to agent
            if selected_agent == "orchestrator" and intent_type != "greeting" and intent_type != "off_topic" and intent_type != "unclear":
                if intent_type == "wants_property":
                    selected_agent = "property"
                elif intent_type == "wants_simulation":
                    selected_agent = "simulation"
                elif intent_type == "wants_nexon":
                    selected_agent = "nexon"
            
            # Validate agent exists
            if selected_agent not in available_agents:
                # If selected agent doesn't exist, use orchestrator
                selected_agent = "orchestrator"
                result["intent_type"] = "unclear"
            
            result["selected_agent"] = selected_agent
            
            # Ensure all required fields exist
            result.setdefault("confidence", 0.7)
            result.setdefault("reason", "LLM router decision")
            result.setdefault("intent_type", intent_type)
            result.setdefault("context", {})
            
            return result
            
        except Exception as e:
            if self._is_fatal_llm_error(e):
                self._llm_available = False
                print("Router notice: LLM unavailable; using keyword routing fallback.")
            else:
                print(f"Router error: {str(e)[:200]}")
            return self._fallback_route(message, available_agents)
    
    def _get_agent_descriptions(self, agents: List[str]) -> str:
        """Get descriptions for available agents."""
        descriptions = {
            "simulation": "CEF financing simulation - handles loan calculations, subsidies, 8-question assessment",
            "nexon": "Real estate consultant (Gaby persona) - property matching, lead qualification, Nexon specialist",
            "property": "Property consultant - 6-question lead qualification + property search (apartment, house, residential, commercial, etc.)",
            "orchestrator": "General assistant - greetings, basic questions, information about services"
        }
        
        return "\n".join([f"- {agent}: {descriptions.get(agent, 'General assistant')}" 
                         for agent in agents])
    
    def _format_history(self, history: List[Dict]) -> str:
        """Format conversation history."""
        if not history:
            return "No recent conversation."
        
        formatted = []
        for msg in history[-3:]:  # Last 3 messages
            role = "User" if msg.get("role") == "user" else "Assistant"
            content = msg.get("content", "")[:100]
            formatted.append(f"{role}: {content}")
        
        return "\n".join(formatted)
    
    # def _fallback_route(self, message: str, available_agents: List[str]) -> Dict[str, Any]:
    #     """Keyword-based fallback routing."""
    #     message_lower = message.lower()
    def _fallback_route(self, message: str, available_agents: List[str]) -> Dict[str, Any]:
        """Keyword-based fallback routing."""
        message_lower = message.lower()
        
        # Casual chat indicators
        casual_indicators = [
            "pizza", "joke", "funny", "haha", "lol", "lmao", "hehe",
            "weather", "time", "day", "today", "tomorrow",
            "how are you", "how you doing", "what's up", "how you been",
            "chat", "chatting", "talking", "conversation",
            "love", "like", "hate", "crazy", "wild", "awesome",
            "tell me a joke", "make me laugh", "you're funny"
        ]
        
        # Check for casual chat first
        is_casual = any(indicator in message_lower for indicator in casual_indicators)
        if is_casual and len(message_lower.split()) < 10:  # Short casual messages
            return {
                "selected_agent": "orchestrator",
                "intent_type": "casual_chat",
                "confidence": 0.8,
                "reason": "Casual chat detected",
                "context": {"is_casual_chat": True}
            }
        
        
        # Simulation keywords (English and support for variations)
        simulation_keywords = [
            "simulate", "simulation", "loan", "finance", "financing", 
            "credit", "interest rate", "installment", "subsidy",
            "calculate loan", "financing simulation", "credit simulation",
            "how much can I borrow", "monthly payment", "interest", "mortgage"
        ]
        
        # Nexon keywords (English and variations)
        nexon_keywords = [
            "nexon", "gaby", "gabby", "consultant", "advisor",
            "real estate", "property", "apartment", "house", "broker",
            "buy", "sell", "looking for property", "find property",
            "real estate agent", "property consultant"
        ]
        
        # Property consultant keywords (English) - NEW
        property_keywords = [
            "property", "apartment", "house", "home", "buy property",
            "rent", "search property", "housing", "real estate investment",
            "bedroom", "bedrooms", "budget", "neighborhood", "neighborhoods", 
            "residential", "commercial", "condo", "condominium", "penthouse", "studio",
            "ready to move", "under construction", "launch", "furnished",
            "find house", "find apartment", "real estate", "estate agent",
            "estate broker", "property search", "looking for home"
        ]
        
        # Count matches
        sim_score = sum(1 for kw in simulation_keywords if kw in message_lower)
        aby_score = sum(1 for kw in nexon_keywords if kw in message_lower)
        prop_score = sum(1 for kw in property_keywords if kw in message_lower)  # NEW
        
        # Priority rules - UPDATED with property consultant
        if sim_score > 0 and sim_score >= aby_score and sim_score >= prop_score:
            agent = "simulation" if "simulation" in available_agents else "orchestrator"
            reason = f"Financing keywords detected ({sim_score} matches)"
        elif "nexon" in message_lower or "gaby" in message_lower:
            agent = "nexon" if "nexon" in available_agents else "orchestrator"
            reason = "Nexon/Gaby explicitly mentioned"
        elif prop_score > 0 and prop_score >= sim_score and prop_score >= aby_score:
            agent = "property" if "property" in available_agents else "orchestrator"
            reason = f"Property keywords detected ({prop_score} matches)"
        elif aby_score > 0:
            agent = "nexon" if "nexon" in available_agents else available_agents[0]
            reason = f"Real estate consultant keywords detected ({aby_score} matches)"
        elif prop_score > 0:  # NEW: Property intent detected
            agent = "property" if "property" in available_agents else available_agents[0]
            reason = f"Property keywords detected ({prop_score} matches)"
        else:
            # Default to orchestrator for unclear intent
            agent = "orchestrator" if "orchestrator" in available_agents else (available_agents[0] if available_agents else "simulation")
            reason = "Default fallback - no clear keywords, routing to orchestrator"
        
        return {
            "selected_agent": agent,
            "confidence": 0.7,
            "reason": reason,
            "context": {}
        }