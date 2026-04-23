# import requests
# import json
# import time

# class SimpleNexonBot:
#     def __init__(self):
#         self.base_url = "http://127.0.0.1:8000"
#         self.phone_number = f"user_{int(time.time())}"
    
#     def test_server(self):
#         """Test if server is running"""
#         try:
#             response = requests.get(f"{self.base_url}/", timeout=5)
#             if response.status_code == 200:
#                 print("✅ Servidor conectado com sucesso!")
#                 return True
#             else:
#                 print(f"❌ Servidor respondeu com erro: {response.status_code}")
#                 return False
#         except Exception as e:
#             print(f"❌ Não consegui conectar ao servidor: {e}")
#             print("\n💡 SOLUÇÃO: Execute em outro terminal:")
#             print("uvicorn main:app --reload --host 127.0.0.1 --port 8000")
#             return False
    
#     def chat(self, message):
#         """Send message to bot"""
#         try:
#             response = requests.post(
#                 f"{self.base_url}/chat",
#                 json={
#                     "phone_number": self.phone_number,
#                     "message": message
#                 },
#                 timeout=10
#             )
#             return response.json()
#         except Exception as e:
#             return {"bot_response": f"Erro: {e}", "qualification_status": "error"}
    
#     def start_conversation(self):
#         """Start simple conversation"""
#         print("=" * 60)
#         print("🤖 ABYARA CONVERSATIONAL BOT")
#         print("=" * 60)
        
#         # Test server first
#         if not self.test_server():
#             return
        
#         print(f"\n📞 Sua sessão: {self.phone_number}")
#         print("💡 Digite 'sair' para encerrar")
#         print("=" * 60)
#         print("\n🤖 Gaby: Olá! Sou a Gaby da Nexon! 🏡")
#         print("Como posso te ajudar a encontrar o imóvel perfeito hoje?")
        
#         while True:
#             user_input = input("\n👤 Você: ").strip()
            
#             if user_input.lower() in ['sair', 'exit', 'quit']:
#                 print("🤖 Gaby: Obrigada pelo contato! Volte sempre! 🏡")
#                 break
            
#             if not user_input:
#                 continue
            
#             # Get bot response
#             response = self.chat(user_input)
            
#             # Display response
#             print(f"\n🤖 Gaby: {response.get('bot_response', 'Sem resposta')}")
            
#             # Show extracted data if any
#             extracted = response.get('extracted_data', {})
#             if extracted:
#                 print(f"\n🔍 [Detectei: {extracted}]")
            
#             # Show qualification status
#             if response.get('is_qualified'):
#                 print("🎯 [LEAD QUALIFICADO - Pronto para corretor!]")

# # Quick test function
# def quick_api_test():
#     """Test the API directly"""
#     print("🧪 TESTE RÁPIDO DA API")
#     print("=" * 50)
    
#     try:
#         # Test root endpoint
#         response = requests.get("http://127.0.0.1:8000/", timeout=5)
#         print(f"✅ Servidor: {response.json()}")
        
#         # Test chat endpoint
#         chat_data = {
#             "phone_number": "test_user",
#             "message": "Oi, quero um apartamento de 2 quartos no Jardins"
#         }
#         response = requests.post("http://127.0.0.1:8000/chat", json=chat_data)
#         result = response.json()
        
#         print(f"✅ API Chat: Funcionando!")
#         print(f"🤖 Resposta: {result.get('bot_response')[:100]}...")
#         print(f"📊 Status: {result.get('qualification_status')}")
        
#         if result.get('extracted_data'):
#             print(f"🔍 Dados extraídos: {result.get('extracted_data')}")
            
#     except Exception as e:
#         print(f"❌ Erro no teste: {e}")
#         print("\n💡 Execute o servidor primeiro:")
#         print("uvicorn main:app --reload --host 127.0.0.1 --port 8000")

# if __name__ == "__main__":
#     print("Escolha o modo:")
#     print("1. Chat interativo")
#     print("2. Teste rápido da API")
    
#     choice = input("> ").strip()
    
#     if choice == "2":
#         quick_api_test()
#     else:
#         bot = SimpleNexonBot()
#         bot.start_conversation()

import time
from datetime import datetime
from models import CRMStatus, LLMResponse, WorkflowType
from state_manager import StateManager
from qualification_engine import QualificationEngine
from llm_service import LLMService

class NexonBotSubsystem:
    def __init__(self):
        self.state_manager = StateManager()
        self.qualification_engine = QualificationEngine()
        self.llm_service = LLMService()
    
    def chat(self, phone_number: str, message: str):
        try:
            state = self.state_manager.get_conversation(phone_number)
            state.message_count += 1
            
            state.conversation_history.append({
                "role": "user", 
                "message": message
            })

            llm_response = self.llm_service.process_conversational_message(message, state)
            
            state = self.qualification_engine.update_state_with_extraction(state, llm_response.extracted_data)
            
            if llm_response.workflow != state.workflow:
                state.workflow = llm_response.workflow

            is_qualified = self.qualification_engine.should_qualify(state, llm_response)
            
            if is_qualified and state.status != CRMStatus.QUALIFIED:
                state.status = CRMStatus.QUALIFIED

            state.conversation_history.append({
                "role": "assistant", 
                "message": llm_response.response_message
            })

            self.state_manager.update_conversation(phone_number, state)

            return {
                "bot_response": llm_response.response_message,
                "extracted_data": llm_response.extracted_data,
                "current_workflow": state.workflow.value,
                "qualification_status": state.status.value,
                "should_handoff": llm_response.should_handoff,
                "is_qualified": is_qualified,
                "crm_status": llm_response.crm_status,
                "kommo_status_id": llm_response.kommo_status_id,
                "qualified_data": llm_response.qualified_data,
                "conversation_summary": llm_response.conversation_summary
            }
            
        except Exception as e:
            return {
                "bot_response": f"Error: {str(e)}",
                "extracted_data": {},
                "current_workflow": "error",
                "qualification_status": "error",
                "should_handoff": False,
                "is_qualified": False,
                "error": str(e)
            }
    
    def handoff(self, phone_number: str):
        state = self.state_manager.get_conversation(phone_number)
        
        is_qualified = self.qualification_engine.should_qualify(state, LLMResponse(
            response_message="",
            extracted_data={},
            workflow=state.workflow,
            should_handoff=False
        ))
        
        if not is_qualified and state.status != CRMStatus.QUALIFIED:
            return {
                "message": "Ainda estou coletando informações para te conectar com o especialista perfeito! 🏡",
                "qualified_data": {},
                "success": False,
                "crm_status": "Pronto para IA",
                "kommo_status_id": 89277543,
                "conversation_summary": "Lead em qualificação - informações insuficientes"
            }
        
        qualified_data = {
            "phone_number": phone_number,
            "neighborhoods": state.neighborhoods,
            "bedrooms": state.bedrooms,
            "budget_min": state.budget_min,
            "budget_max": state.budget_max,
            "property_type": state.property_type,
            "purchase_goal": state.purchase_goal,
            "minimum_footage": state.minimum_footage,
            "product_interest": state.product_interest,
            "message_count": state.message_count,
            "workflow": state.workflow.value,
            "qualification_timestamp": datetime.now().isoformat(),
            "conversation_history_preview": state.conversation_history[-3:] if state.conversation_history else []
        }
        
        conversation_summary = f"Cliente busca {state.property_type or 'imóvel'} com {state.bedrooms} dormitórios em {', '.join(state.neighborhoods)} com orçamento de R$ {state.budget_min:,.0f}".replace(",", ".")
        
        handoff_message = (
            "Perfeito! 🎉 Vou conectar você agora com nosso corretor especialista! "
            "Ele terá todas as informações que você compartilhou e entrará em contato em instantes para te ajudar a encontrar o imóvel perfeito! 🏡✨"
        )
        
        return {
            "message": handoff_message,
            "qualified_data": qualified_data,
            "success": True,
            "crm_status": "Qualificado",
            "kommo_status_id": 89277547,
            "conversation_summary": conversation_summary
        }
    
    def get_conversation(self, phone_number: str):
        return self.state_manager.conversations.get(phone_number)
    
    def delete_conversation(self, phone_number: str):
        if phone_number in self.state_manager.conversations:
            del self.state_manager.conversations[phone_number]
            return True
        return False
    
    def get_qualified_leads(self):
        qualified_leads = []
        
        for phone, state in self.state_manager.conversations.items():
            if state.status == CRMStatus.QUALIFIED:
                qualified_leads.append({
                    "phone_number": phone,
                    "message_count": state.message_count,
                    "extracted_data": {
                        "neighborhoods": state.neighborhoods,
                        "bedrooms": state.bedrooms,
                        "budget": f"R$ {state.budget_min:,.0f}".replace(",", ".") if state.budget_min else None,
                        "property_type": state.property_type,
                        "purchase_goal": state.purchase_goal,
                        "minimum_footage": state.minimum_footage
                    },
                    "conversation_preview": state.conversation_history[-2:] if state.conversation_history else []
                })
        
        return {
            "qualified_leads": qualified_leads,
            "total_qualified": len(qualified_leads)
        }

def interactive_chat():
    bot = NexonBotSubsystem()
    phone = f"user_{int(time.time())}"
    
    print(f"\n🤖 GABY - Nexon Assistant")
    print("=" * 60)
    print(f"📞 Your session: {phone}")
    print("💬 Type 'sair', 'exit' or 'quit' to end")
    print("💼 Type 'handoff' to transfer to a broker")
    print("📊 Type 'status' to see qualification details")
    print("📋 Type 'resumo' to see a summary of the conversation")
    print("🧹 Type 'limpar' to clear the current conversation")
    print("👥 Type 'leads' to see qualified leads (admin)")
    print("=" * 60)
    
    while True:
        user_input = input("\n👤 You: ").strip()
        
        if user_input.lower() in ['sair', 'exit', 'quit']:
            print("🤖 Gaby: Thanks for reaching out! Come back anytime! 🏡")
            break
        
        elif user_input.lower() == 'handoff':
            result = bot.handoff(phone)
            print(f"\n🤖 Gaby: {result['message']}")
            if result['success']:
                print("✅ Handoff completed successfully!")
            continue
        
        elif user_input.lower() == 'status':
            state = bot.get_conversation(phone)
            if state:
                print(f"\n📊 Conversation status:")
                print(f"   Messages: {state.message_count}")
                print(f"   Status: {state.status.value}")
                print(f"   Workflow: {state.workflow.value}")
                print(f"   Qualified: {state.status == CRMStatus.QUALIFIED}")
                
                print(f"\n📋 Collected data:")
                if state.neighborhoods:
                    print(f"   Neighborhoods: {', '.join(state.neighborhoods)}")
                if state.bedrooms:
                    print(f"   Bedrooms: {state.bedrooms}")
                if state.budget_min:
                    print(f"   Budget: R$ {state.budget_min:,.0f}".replace(",", "."))
                if state.property_type:
                    print(f"   Type: {state.property_type}")
                if state.purchase_goal:
                    print(f"   Goal: {state.purchase_goal}")
            continue
        
        elif user_input.lower() == 'resumo':
            state = bot.get_conversation(phone)
            if state and state.conversation_history:
                print(f"\n📜 Conversation history:")
                for msg in state.conversation_history[-5:]:
                    role = "👤 You" if msg["role"] == "user" else "🤖 Gaby"
                    print(f"   {role}: {msg['message'][:100]}...")
            continue
        
        elif user_input.lower() == 'limpar':
            if bot.delete_conversation(phone):
                print("✅ Conversation cleared successfully!")
                phone = f"user_{int(time.time())}"
                print(f"🆕 New session: {phone}")
            else:
                print("❌ No conversation to clear.")
            continue
        
        elif user_input.lower() == 'leads':
            result = bot.get_qualified_leads()
            print(f"\n👥 Qualified leads: {result['total_qualified']}")
            for lead in result['qualified_leads']:
                print(f"\n   📞 {lead['phone_number']}")
                print(f"   📊 {lead['extracted_data']}")
            continue
        
        result = bot.chat(phone, user_input)
        
        print(f"\n🤖 Gaby: {result['bot_response']}")
        
        if result.get('extracted_data'):
            extracted = result['extracted_data']
            if extracted:
                print(f"🔍 [Gaby detected: {extracted}]")
        
        if result['is_qualified']:
            print("🎯 [QUALIFIED LEAD - Ready for broker!]")
            print(f"📋 Summary: {result.get('conversation_summary', '')}")
        
        print(f"📊 CRM status: {result.get('crm_status', 'N/A')}")

def quick_test():
    bot = NexonBotSubsystem()
    test_cases = [
        ("Hi Gaby, how are you?", "Greeting"),
        ("I want a 2-bedroom apartment in downtown up to $900,000", "Complete qualification"),
        ("Can I talk to a broker?", "Human request"),
        ("I want to schedule a visit", "Visit request"),
        ("I'm just researching", "Objection"),
    ]
    
    print("🧪 QUICK TEST - Gaby's Behavior")
    print("=" * 60)
    
    for i, (message, scenario) in enumerate(test_cases):
        print(f"\n📋 SCENARIO {i+1}: {scenario}")
        print(f"👤: {message}")
        
        result = bot.chat(f"test_{i}", message)
        
        print(f"🤖 Gaby: {result['bot_response']}")
        print(f"✅ Qualified: {result['is_qualified']}")
        print(f"📊 Workflow: {result['current_workflow']}")
        
        if result['is_qualified']:
            print("🎯 QUALIFIED LEAD!")

if __name__ == "__main__":
    print("🔧 Gaby System - Nexon Assistant")
    print("\nChoose a mode:")
    print("1. Interactive chat with Gaby")
    print("2. Quick scenario test")
    
    choice = input("> ").strip()
    
    if choice == "2":
        quick_test()
    else:
        interactive_chat()