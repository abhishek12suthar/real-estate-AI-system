# #!/usr/bin/env python3
# """
# Main entry point for testing the orchestrator locally.
# """
# import asyncio
# import os
# from dotenv import load_dotenv

# # Load environment variables - try multiple locations
# from pathlib import Path
# env_paths = [
#     Path(".env"),  # Current directory (root)
#     Path("multi_agent_system/.env"),  # multi_agent_system directory
#     Path(__file__).parent / ".env",  # Same directory as main.py
#     Path(__file__).parent / "multi_agent_system" / ".env",  # multi_agent_system from main.py location
# ]
# for env_path in env_paths:
#     if env_path.exists():
#         load_dotenv(env_path)
#         print(f"✅ Loaded .env from: {env_path}")
#         break
# else:
#     # Try default behavior
#     load_dotenv()
#     load_dotenv("multi_agent_system/.env")  # Also try this common location

# from multi_agent_system.orchestrator.simple_orchestrator import SimpleOrchestrator
# from multi_agent_system.orchestrator.adapters import SimulationAdapter, NexonAdapter

# async def interactive_test():
#     """Interactive test of the orchestrator."""
    
#     # Initialize orchestrator
#     api_key = os.getenv("OPENAI_API_KEY")
#     if not api_key:
#         print("❌ OPENAI_API_KEY not found in .env file")
#         print("\n📝 To fix this:")
#         print("   1. Create a .env file in the project root")
#         print("   2. Add your OpenAI API key: OPENAI_API_KEY=sk-your-key-here")
#         print("   3. See .env.example for a template")
#         print("\n💡 You can also set it as an environment variable:")
#         print("   $env:OPENAI_API_KEY='sk-your-key-here'  # PowerShell")
#         print("   export OPENAI_API_KEY='sk-your-key-here'  # Bash")
#         return
    
#     orchestrator = SimpleOrchestrator(api_key)
    
#     # Register agents
#     orchestrator.register_agent("simulation", SimulationAdapter())
#     orchestrator.register_agent("nexon", NexonAdapter())
    
#     print("\n" + "="*60)
#     print("🚀 Aira Orchestrator - Interactive Test")
#     print("="*60)
#     print("Type messages to test routing. Commands:")
#     print("  history - Show conversation history")
#     print("  clear   - Clear current session")
#     print("  agents  - List registered agents")
#     print("  quit    - Exit")
#     print("="*60 + "\n")
    
#     user_id = "test_user"
#     session_id = None
    
#     while True:
#         try:
#             user_input = input("You: ").strip()
#         except (EOFError, KeyboardInterrupt):
#             print("\nGoodbye!")
#             break
        
#         if not user_input:
#             continue
        
#         # Handle commands
#         if user_input.lower() == 'quit':
#             print("Goodbye!")
#             break
#         elif user_input.lower() == 'history':
#             if session_id:
#                 history = orchestrator.get_session_history(session_id)
#                 print("\n📜 History:")
#                 for msg in history:
#                     role = "You" if msg['role'] == 'user' else "Bot"
#                     print(f"  {role}: {msg['content'][:80]}...")
#             else:
#                 print("No active session.")
#             continue
#         elif user_input.lower() == 'clear':
#             if session_id:
#                 orchestrator.clear_session(session_id)
#                 print("Session cleared.")
#             continue
#         elif user_input.lower() == 'agents':
#             print("\n🤖 Registered agents:")
#             for name, adapter in orchestrator.agents.items():
#                 print(f"  • {name}: {adapter.get_description()}")
#             continue
        
#         # Process message
#         print("⏳ Processing...")
#         result = await orchestrator.process_message(user_id, user_input, session_id)
        
#         # Update session ID
#         session_id = result['session_id']
        
#         # Display result - use persona from payload if available, otherwise use bot name
#         if result.get('bot') == 'orchestrator':
#             bot_name = "Aira"
#         elif result.get('persona'):
#             bot_name = result['persona']  # Use persona from payload (e.g., "Gaby" for Nexon)
#         elif result.get('bot'):
#             bot_name = result['bot'].upper()
#         else:
#             bot_name = "ERROR"
        
#         print(f"\n🤖 {bot_name}: {result.get('reply', 'No response')}")
        
#         # Only show routing details if available and not orchestrator
#         if result.get('bot') and result['bot'] != 'orchestrator':
#             if 'confidence' in result:
#                 print(f"   Confidence: {result['confidence']:.0%}")
#             if 'routing_reason' in result:
#                 print(f"   Reason: {result['routing_reason']}")
#         print()

# if __name__ == "__main__":
#     asyncio.run(interactive_test())




#!/usr/bin/env python3
"""
Main entry point for testing the orchestrator locally.
"""
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables - try multiple locations
from pathlib import Path
env_paths = [
    Path(".env"),  # Current directory (root)
    Path("multi_agent_system/.env"),  # multi_agent_system directory
    Path(__file__).parent / ".env",  # Same directory as main.py
    Path(__file__).parent / "multi_agent_system" / ".env",  # multi_agent_system from main.py location
]
for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        break
else:
    # Try default behavior
    load_dotenv()
    load_dotenv("multi_agent_system/.env")  # Also try this common location

from multi_agent_system.orchestrator.simple_orchestrator import SimpleOrchestrator
from multi_agent_system.orchestrator.adapters import SimulationAdapter, NexonAdapter, PropertyConsultantAdapter

async def interactive_test():
    """Interactive test of the orchestrator."""
    
    # Initialize orchestrator
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found in .env file")
        print("\n📝 To fix this:")
        print("   1. Create a .env file in the project root")
        print("   2. Add your OpenAI API key: OPENAI_API_KEY=sk-your-key-here")
        print("   3. See .env.example for a template")
        print("\n💡 You can also set it as an environment variable:")
        print("   $env:OPENAI_API_KEY='sk-your-key-here'  # PowerShell")
        print("   export OPENAI_API_KEY='sk-your-key-here'  # Bash")
        return
    
    orchestrator = SimpleOrchestrator(api_key)
    
    # Register agents - ADDED PROPERTY CONSULTANT
    orchestrator.register_agent("simulation", SimulationAdapter())
    orchestrator.register_agent("nexon", NexonAdapter())
    orchestrator.register_agent("property", PropertyConsultantAdapter())  # NEW AGENT
    
    # Simple greeting (avoid emoji to support non-UTF8 Windows consoles)
    print("\nHi! I'm Aira, your real estate consultant. How can I help you today?\n")
    
    user_id = "test_user"
    session_id = None
    
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        
        if not user_input:
            continue
        
        # Handle commands
        if user_input.lower() == 'quit':
            print("Goodbye!")
            break
        elif user_input.lower() == 'history':
            if session_id:
                history = orchestrator.get_session_history(session_id)
                print("\n📜 History:")
                for msg in history:
                    role = "You" if msg['role'] == 'user' else "Bot"
                    print(f"  {role}: {msg['content'][:80]}...")
            else:
                print("No active session.")
            continue
        elif user_input.lower() == 'clear':
            if session_id:
                orchestrator.clear_session(session_id)
                print("Session cleared.")
            continue
        elif user_input.lower() == 'agents':
            print("\n🤖 Registered agents:")
            for name, adapter in orchestrator.agents.items():
                print(f"  • {name}: {adapter.get_description()}")
            continue
        elif user_input.lower() == 'status':
            if session_id:
                session = orchestrator.session_manager.get_session(user_id, session_id)
                print(f"\n📊 Session Status:")
                print(f"  Session ID: {session_id}")
                print(f"  Messages: {len(session.messages)}")
                print(f"  Last activity: {session.last_activity}")
            else:
                print("No active session.")
            continue
        elif user_input.lower() == 'test property':
            # Quick test of property consultant
            test_messages = [
                "I want to buy an apartment",
                "Apartment",
                "Downtown area",
                "2 bedrooms",
                "up to 500 thousand",
                "Ready to move in",
                "Residential",
                "search"
            ]
            print("\n🔧 Testing Property Consultant flow...")
            for test_msg in test_messages:
                print(f"\nYou: {test_msg}")
                result = await orchestrator.process_message(user_id, test_msg, session_id)
                session_id = result['session_id']
                bot_name = result.get('persona', result.get('bot', 'Bot').upper())
                print(f"🤖 {bot_name}: {result.get('reply', 'No response')[:100]}...")
            continue
        
        # Process message
        result = await orchestrator.process_message(user_id, user_input, session_id)
        
        # Update session ID
        session_id = result['session_id']
        
        # Display result - Aira is always the bot name, except for Nexon which has Gaby persona
        if result.get('persona') == 'Gaby':
            bot_name = "Gaby"  # Only Nexon has a different persona
        else:
            bot_name = "Aira"  # Always show Aira for orchestrator, simulation, and property consultant
        
        print(f"\n🤖 {bot_name}: {result.get('reply', 'No response')}\n")

if __name__ == "__main__":
    asyncio.run(interactive_test())