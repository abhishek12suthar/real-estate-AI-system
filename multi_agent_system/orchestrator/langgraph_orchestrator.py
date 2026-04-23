"""
AiraOrchestrator - Main orchestrator that routes to agents.
Wraps SimpleOrchestrator and manages agent routing.
"""
from typing import Dict, Any, Optional
from .adapters import PropertyConsultantAdapter, SimulationAdapter, NexonAdapter
from .simple_orchestrator import SimpleOrchestrator


class AiraOrchestrator:
    """Main orchestrator for routing messages to appropriate agents."""
    
    def __init__(self, openai_api_key: str):
        self.openai_api_key = openai_api_key
        self.orchestrator = SimpleOrchestrator(openai_api_key)
        
        # Register all agents
        self._register_agents()
    
    def _register_agents(self):
        """Register all available agents."""
        try:
            # Property Consultant Agent
            property_adapter = PropertyConsultantAdapter()
            self.orchestrator.register_agent("property", property_adapter)
        except Exception as e:
            print(f"Warning: Could not register property agent: {e}")
        
        try:
            # Simulation Agent
            simulation_adapter = SimulationAdapter()
            self.orchestrator.register_agent("simulation", simulation_adapter)
        except Exception as e:
            print(f"Warning: Could not register simulation agent: {e}")
        
        try:
            # Nexon Agent
            nexon_adapter = NexonAdapter()
            self.orchestrator.register_agent("nexon", nexon_adapter)
        except Exception as e:
            print(f"Warning: Could not register nexon agent: {e}")
    
    async def handle_message(self, user_id: str, message: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Main entry point for processing messages.
        Routes to appropriate agent based on intent.
        """
        try:
            # Use the simple orchestrator to process the message
            result = await self.orchestrator.process_message(
                user_id=user_id,
                message=message,
                session_id=session_id
            )
            
            return result
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            
            return {
                "success": False,
                "bot": "error",
                "reply": "An error occurred while processing your message. Please try again.",
                "payload": {
                    "error": str(e),
                    "error_details": error_details
                }
            }
