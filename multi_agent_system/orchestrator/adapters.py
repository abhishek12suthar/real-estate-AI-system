"""
Adapters for different agents - bridge between orchestrator and agents.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime
import asyncio





class AgentAdapter(ABC):
    """Base class for all agent adapters."""
    
    @abstractmethod
    async def process(self, session_id: str, message: str, context: Dict = None) -> Dict[str, Any]:
        """Process a message through this agent."""
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """Get agent description for routing."""
        pass
    
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities (for future use)."""
        return []

class PropertyConsultantAdapter(AgentAdapter):
    """Adapter for the Property Consultant Bot - Simple pass-through."""
    
    def __init__(self):
        try:
            from multi_agent_system.agents.property_consultant.property_consultant import PropertyConsultantBot
            import openai
            import os
            from dotenv import load_dotenv
            
            # CRITICAL: Load .env file if not already loaded
            # Try multiple common locations
            from pathlib import Path
            env_paths = [
                Path(".env"),
                Path("multi_agent_system/.env"),
                Path(__file__).parent.parent.parent / ".env",
                Path(__file__).parent.parent.parent / "multi_agent_system" / ".env"
            ]
            env_loaded = False
            for env_path in env_paths:
                if env_path.exists():
                    load_dotenv(env_path, override=False)
                    env_loaded = True
                    break
            
            # Also try default load_dotenv() as fallback
            if not env_loaded:
                load_dotenv(override=False)
            
            # Get OpenAI API key from environment
            openai_api_key = os.getenv('OPENAI_API_KEY')
            if not openai_api_key:
                error_msg = "OPENAI_API_KEY not found in environment variables. Please set it in .env file or environment."
                raise ValueError(error_msg)
            
            # Create OpenAI client
            openai_client = openai.AsyncOpenAI(api_key=openai_api_key)
            
            # Initialize the bot with OpenAI client
            self.bot = PropertyConsultantBot(openai_client=openai_client)
            self._sessions = {}
            
            # Verify bot was initialized successfully
            if self.bot is None:
                raise RuntimeError("PropertyConsultantBot initialization returned None")
            
        except ImportError as e:
            import traceback
            self.bot = None
            self._sessions = {}
        except Exception as e:
            import traceback
            self.bot = None
            self._sessions = {}
    
    def get_description(self) -> str:
        return "Property Consultant - Lead qualification (bedroom, purpose, budget) + property search"
    
    async def process(self, session_id: str, message: str, context: Dict = None) -> Dict[str, Any]:
        """Simple pass-through to Property Consultant bot."""
        
        # If bot failed to initialize, return error with helpful message
        if not self.bot:
            error_msg = "Bot not initialized - check console logs for initialization errors"
            return {
                "reply": "Sorry, the property consultant is not available right now. Please check if the service was started correctly.",
                "payload": {
                    "agent": "property_consultant",
                    "session_id": session_id,
                    "error": error_msg
                }
            }
        
        try:
            # SAFEGUARD #1: Ensure session_id is always provided
            if not session_id:
                # Generate a session_id from context if available
                if context and 'user_id' in context:
                    session_id = f"prop_{context['user_id']}_{datetime.now().strftime('%H%M%S')}"
                else:
                    session_id = f"prop_unknown_{datetime.now().strftime('%H%M%S')}"
            
            # Get user_id from context or generate from session_id
            user_id = f"user_{session_id}" if not context or 'user_id' not in context else context['user_id']
            
            # SAFEGUARD #3: Verify bot is still valid before processing
            if not self.bot:
                raise RuntimeError("PropertyConsultantBot became None after initialization - check initialization logs")
            
            # SIMPLE PASS-THROUGH: Call the bot's process_message method directly
            result = await self.bot.process_message(
                user_id=user_id,
                message=message,
                session_id=session_id
            )
            
            # Return exactly what the bot returns, with minimal adaptation
            return {
                "reply": result['reply'],
                "suggestedReplies": result.get('suggested_replies', []),
                "payload": {
                    "agent": "property_consultant",
                    "session_id": session_id,
                    "collected_fields": result.get('collected_fields', {}),
                    "is_qualified": result.get('is_qualified', False),
                    "all_questions_answered": result.get('all_questions_answered', False),
                    "key_attributes_present": result.get('key_attributes_present', 0),
                    "search_performed": result.get('search_performed', False),
                    "properties_found": result.get('properties_found', 0)
                }
            }
            
        except Exception as e:
            import traceback
            error_traceback = traceback.format_exc()
            print(f"❌ PropertyConsultantAdapter Error: {str(e)}")
            print(f"Traceback:\n{error_traceback}")
            
            # On error, return a helpful message - NO MOCK LOGIC
            return {
                "reply": "An error occurred while processing your message. Please try again.",
                "payload": {
                    "agent": "property_consultant",
                    "session_id": session_id,
                    "error": str(e),
                    "error_type": type(e).__name__,
                    "error_traceback": error_traceback
                }
            }



class SimulationAdapter(AgentAdapter):
    """Adapter for simulation agent."""
    
    def __init__(self):
        try:
            # Import the Enhanced chatbot that has run_simulation capability
            from multi_agent_system.agents.simulation_agent.chatbot_structure import EnhancedFinancingChatbot
            from multi_agent_system.agents.simulation_agent.data_reader import EnhancedDataReader
            import os
            
            self.bot_class = EnhancedFinancingChatbot
            self.data_reader_class = EnhancedDataReader
            self._sessions = {}
            
            # Find the Excel file path
            excel_file = "Tabela_Financiamento_CEF _ Old.xlsx"
            excel_paths = [
                excel_file,
                f"multi_agent_system/agents/simulation_agent/{excel_file}",
                os.path.join(os.path.dirname(__file__), "..", "agents", "simulation_agent", excel_file)
            ]
            
            self.excel_path = None
            for path in excel_paths:
                if os.path.exists(path):
                    self.excel_path = path
                    break
            
            # Suppress loading messages for cleaner display
            if not self.excel_path:
                pass  # Excel file not found - will raise error when needed
                
        except ImportError as e:
            self.bot_class = None
            self.data_reader_class = None
            self.excel_path = None
    
    def get_description(self) -> str:
        return "CEF financing simulation - 8-question assessment, loan calculations, subsidy analysis"
    
    async def process(self, session_id: str, message: str, context: Dict = None) -> Dict[str, Any]:
        """Process message through simulation chatbot."""
        
        # SAFEGUARD #1: Ensure session_id is always provided
        if not session_id:
            if context and 'user_id' in context:
                session_id = f"sim_{context['user_id']}_{datetime.now().strftime('%H%M%S')}"
            else:
                session_id = f"sim_unknown_{datetime.now().strftime('%H%M%S')}"
        
        # Get or create session - ALWAYS use real bot, no fallback
        if session_id not in self._sessions:
            if not self.bot_class:
                raise RuntimeError("Simulation bot class not available. Check imports.")
            
            if not self.excel_path:
                raise RuntimeError(f"Excel file not found. Please ensure 'Tabela_Financiamento_CEF _ Old.xlsx' exists in the simulation_agent folder.")
            
            try:
                # Initialize with data reader for simulation capability - THIS IS THE REAL BOT
                data_reader = self.data_reader_class(self.excel_path)
                bot = self.bot_class(data_reader)
                self._sessions[session_id] = {
                    'bot': bot,
                    'history': []
                }
            except Exception as e:
                import traceback
                error_details = traceback.format_exc()
                raise RuntimeError(f"Cannot initialize simulation bot: {e}")
        
        session = self._sessions[session_id]
        bot = session['bot']
        
        if not bot:
            raise RuntimeError("Bot instance is None - initialization failed")
        
        # Use REAL bot from agents folder - DIRECT CALL, NO ADAPTER LOGIC
        # Check if this is first message
        if not session['history']:
            reply = bot.start_conversation()
        else:
            # DIRECTLY call the bot's process_answer - this is the REAL bot method
            result = bot.process_answer(message)
            
            # Check bot's internal state
            responses = bot.get_user_responses()
            current_index = bot.conversation_context.get('current_question_index', 0)
            
            # Check if we have all required answers (force completion check)
            required_fields = ['income', 'applicant_type', 'age', 'has_fgts', 'has_dependents', 'has_property', 'down_payment']
            # FGTS balance is conditional
            if responses.get('has_fgts') == 'Yes':
                required_fields.append('fgts_balance')
            
            has_all_answers = all(field in responses and responses[field] for field in required_fields)
            
            # CRITICAL: Force completion if we have all answers, even if bot doesn't detect it
            if has_all_answers:
                if result.get('status') != 'completed':
                    result['status'] = 'completed'
                    result['data'] = responses
            
            if result['status'] == 'next_question':
                question = result.get('question')
                if question:
                    reply = question
                else:
                    # No question returned - check if complete
                    if has_all_answers:
                        result['status'] = 'completed'
                    else:
                        reply = "Por favor, responda a pergunta atual de forma mais clara."
            elif result['status'] == 'completed':
                # Run simulation - EnhancedFinancingChatbot has this method
                if hasattr(bot, 'run_simulation'):
                    try:
                        sim_result = bot.run_simulation()
                        reply = f"✅ **QUESTIONNAIRE COMPLETE!** ✅\n\n**SIMULATION RESULTS:**\n\n{sim_result}\n\n📋 **COLLECTED DATA:**\n"
                        
                        # Add collected data
                        for key, value in responses.items():
                            reply += f"• {key.replace('_', ' ').title()}: {value}\n"
                    except Exception as e:
                        import traceback
                        error_details = traceback.format_exc()
                        reply = f"✅ Questionnaire complete! Thank you for providing the information.\n\n⚠️ Error during simulation: {str(e)}\n\nPlease contact a CEF consultant for detailed analysis."
                else:
                    reply = "✅ Questionnaire complete! Thank you for answering all questions. A consultant will contact you shortly."
            else:
                reply = "Please answer the current question."
        
        session['history'].append({"role": "user", "content": message})
        session['history'].append({"role": "assistant", "content": reply})
        
        return {
            "reply": reply,
            "payload": {
                "agent": "simulation",
                "session_id": session_id,
                "conversation_length": len(session['history']),
                "status": "completed" if (hasattr(bot, 'is_conversation_complete') and bot.is_conversation_complete()) else "in_progress"
            }
        }

class NexonAdapter(AgentAdapter):
    """Adapter for Nexon agent."""
    
    def __init__(self):
        # Simple mock for now
        self._sessions = {}
    
    def get_description(self) -> str:
        return "Nexon real estate consultant (Gaby) - property matching, lead qualification"
    
    async def process(self, session_id: str, message: str, context: Dict = None) -> Dict[str, Any]:
        """Process message through Nexon agent."""
        
        # SAFEGUARD: Ensure session_id is always provided
        if not session_id:
            if context and 'user_id' in context:
                session_id = f"aby_{context['user_id']}_{datetime.now().strftime('%H%M%S')}"
            else:
                session_id = f"aby_unknown_{datetime.now().strftime('%H%M%S')}"
        
        # Mock responses for testing
        responses = [
            "Hi! I'm Gaby from Nexon. How can I help you find properties today?",
            "I understand your interest! I can help you find the perfect property.",
            "To help you better, tell me: what region are you looking for?",
            "How many bedrooms do you need?",
            "What's your approximate budget?",
            "Great! I'll search for the best options for you."
        ]
        
        if session_id not in self._sessions:
            self._sessions[session_id] = {'step': 0}
        
        session = self._sessions[session_id]
        step = min(session['step'], len(responses) - 1)
        reply = responses[step]
        
        session['step'] += 1
        
        return {
            "reply": reply,
            "payload": {
                "agent": "nexon",
                "persona": "Gaby",
                "step": step
            }
        }