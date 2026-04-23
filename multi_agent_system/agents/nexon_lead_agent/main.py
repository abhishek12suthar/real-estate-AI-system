

# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from dotenv import load_dotenv

# # Import all models individually to avoid issues
# from models import ChatRequest, ChatResponse, HandoffResponse, CRMStatus
# from state_manager import StateManager
# from qualification_engine import QualificationEngine
# from llm_service import LLMService

# load_dotenv()

# app = FastAPI(
#     title="Nexon Conversational Bot", 
#     version="3.0.0",
#     description="Friendly property agent that chats naturally with users"
# )

# # Add CORS for testing
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# state_manager = StateManager()
# qualification_engine = QualificationEngine()
# llm_service = LLMService()

# @app.get("/")
# async def root():
#     return {
#         "message": "Nexon Conversational Bot is online! 🏡", 
#         "status": "active",
#         "version": "3.0.0",
#         "mode": "conversational"
#     }

# @app.post("/chat", response_model=ChatResponse)
# async def chat_endpoint(request: ChatRequest):
#     try:
#         # Get or create conversation state
#         state = state_manager.get_conversation(request.phone_number)
#         state.message_count += 1
        
#         # Store user message
#         state.conversation_history.append({
#             "role": "user", 
#             "message": request.message
#         })

#         # Process with conversational LLM
#         llm_response = llm_service.process_conversational_message(request.message, state)
        
#         # Update state with extracted data
#         state = qualification_engine.update_state_with_extraction(state, llm_response.extracted_data)
        
#         # Update workflow if changed
#         if llm_response.workflow != state.workflow:
#             state.workflow = llm_response.workflow

#         # Check qualification status (silently in backend)
#         is_qualified = qualification_engine.should_qualify(state, llm_response)
        
#         if is_qualified and state.status != CRMStatus.QUALIFIED:
#             state.status = CRMStatus.QUALIFIED

#         # Store bot response
#         state.conversation_history.append({
#             "role": "assistant", 
#             "message": llm_response.response_message
#         })

#         # Save updated state
#         state_manager.update_conversation(request.phone_number, state)

#         return ChatResponse(
#             bot_response=llm_response.response_message,
#             extracted_data=llm_response.extracted_data,
#             current_workflow=state.workflow.value,
#             qualification_status=state.status.value,
#             should_handoff=False,
#             is_qualified=is_qualified
#         )
        
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

# @app.post("/handoff/{phone_number}", response_model=HandoffResponse)
# async def manual_handoff(phone_number: str):
#     """
#     Manual handoff when user is ready to talk to a human agent
#     """
#     state = state_manager.get_conversation(phone_number)
    
#     if state.status != CRMStatus.QUALIFIED:
#         return HandoffResponse(
#             message="Ainda estou coletando informações para te conectar com o especialista perfeito! 🏡",
#             qualified_data={},
#             success=False
#         )
    
#     # Prepare qualified data for broker
#     qualified_data = {
#         "neighborhoods": state.neighborhoods,
#         "bedrooms": state.bedrooms,
#         "budget_min": state.budget_min,
#         "budget_max": state.budget_max,
#         "property_type": state.property_type,
#         "purchase_goal": state.purchase_goal,
#         "minimum_footage": state.minimum_footage,
#         "product_interest": state.product_interest,
#         "message_count": state.message_count,
#         "conversation_summary": f"Cliente busca {state.property_type or 'imóvel'} com {state.bedrooms} dormitórios em {', '.join(state.neighborhoods)} com orçamento de R$ {state.budget_min:,.0f}".replace(",", ".")
#     }
    
#     handoff_message = (
#         "Perfeito! 🎉 Vou conectar você agora com nosso corretor especialista! "
#         "Ele terá todas as informações que você compartilhou e entrará em contato em instantes para te ajudar a encontrar o imóvel perfeito! 🏡✨"
#     )
    
#     return HandoffResponse(
#         message=handoff_message,
#         qualified_data=qualified_data,
#         success=True
#     )

# @app.get("/conversation/{phone_number}")
# async def get_conversation(phone_number: str):
#     state = state_manager.conversations.get(phone_number)
#     if not state:
#         raise HTTPException(status_code=404, detail="Conversation not found")
#     return state

# @app.get("/admin/qualified-leads")
# async def get_qualified_leads():
#     """
#     Admin endpoint to see all qualified leads waiting for handoff
#     """
#     qualified_leads = []
    
#     for phone, state in state_manager.conversations.items():
#         if state.status == CRMStatus.QUALIFIED:
#             qualified_leads.append({
#                 "phone_number": phone,
#                 "message_count": state.message_count,
#                 "extracted_data": {
#                     "neighborhoods": state.neighborhoods,
#                     "bedrooms": state.bedrooms,
#                     "budget": f"R$ {state.budget_min:,.0f}".replace(",", ".") if state.budget_min else None,
#                     "property_type": state.property_type,
#                     "purchase_goal": state.purchase_goal,
#                     "minimum_footage": state.minimum_footage
#                 },
#                 "conversation_preview": state.conversation_history[-2:] if state.conversation_history else []
#             })
    
#     return {
#         "qualified_leads": qualified_leads,
#         "total_qualified": len(qualified_leads)
#     }

# @app.delete("/conversation/{phone_number}")
# async def delete_conversation(phone_number: str):
#     """
#     Delete a conversation by phone number
#     """
#     if phone_number in state_manager.conversations:
#         del state_manager.conversations[phone_number]
#         return {"message": f"Conversation for {phone_number} deleted successfully"}
#     else:
#         raise HTTPException(status_code=404, detail="Conversation not found")

# @app.get("/health")
# async def health_check():
#     """
#     Health check endpoint
#     """
#     return {
#         "status": "healthy",
#         "service": "Nexon Conversational Bot",
#         "active_conversations": len(state_manager.conversations)
#     }

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)


from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from datetime import datetime

# Import all models individually to avoid issues
from models import ChatRequest, ChatResponse, HandoffResponse, CRMStatus, LLMResponse, WorkflowType
from state_manager import StateManager
from qualification_engine import QualificationEngine
from llm_service import LLMService

load_dotenv()

app = FastAPI(
    title="Nexon Conversational Bot", 
    version="3.0.0",
    description="Friendly property agent that chats naturally with users"
)

# Add CORS for testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

state_manager = StateManager()
qualification_engine = QualificationEngine()
llm_service = LLMService()

@app.get("/")
async def root():
    return {
        "message": "Nexon Conversational Bot is online! 🏡", 
        "status": "active",
        "version": "3.0.0",
        "mode": "conversational"
    }

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        # Get or create conversation state
        state = state_manager.get_conversation(request.phone_number)
        state.message_count += 1
        
        # Store user message
        state.conversation_history.append({
            "role": "user", 
            "message": request.message
        })

        # Process with conversational LLM
        llm_response = llm_service.process_conversational_message(request.message, state)
        
        # Update state with extracted data
        state = qualification_engine.update_state_with_extraction(state, llm_response.extracted_data)
        
        # Update workflow if changed
        if llm_response.workflow != state.workflow:
            state.workflow = llm_response.workflow

        # Check qualification status (silently in backend)
        is_qualified = qualification_engine.should_qualify(state, llm_response)
        
        if is_qualified and state.status != CRMStatus.QUALIFIED:
            state.status = CRMStatus.QUALIFIED

        # Store bot response
        state.conversation_history.append({
            "role": "assistant", 
            "message": llm_response.response_message
        })

        # Save updated state
        state_manager.update_conversation(request.phone_number, state)

        return ChatResponse(
            bot_response=llm_response.response_message,
            extracted_data=llm_response.extracted_data,
            current_workflow=state.workflow.value,
            qualification_status=state.status.value,
            should_handoff=llm_response.should_handoff,
            is_qualified=is_qualified,
            # NEW FIELDS:
            crm_status=llm_response.crm_status,
            kommo_status_id=llm_response.kommo_status_id,
            qualified_data=llm_response.qualified_data,
            conversation_summary=llm_response.conversation_summary
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.post("/handoff/{phone_number}", response_model=HandoffResponse)
async def manual_handoff(phone_number: str):
    """
    Enhanced handoff endpoint with complete qualified data
    """
    state = state_manager.get_conversation(phone_number)
    
    # Get current qualification status
    is_qualified = qualification_engine.should_qualify(state, LLMResponse(
        response_message="",
        extracted_data={},
        workflow=state.workflow,
        should_handoff=False
    ))
    
    if not is_qualified and state.status != CRMStatus.QUALIFIED:
        return HandoffResponse(
            message="I'm still collecting information to connect you with the perfect specialist! 🏡",
            qualified_data={},
            success=False,
            crm_status="Ready for AI",
            kommo_status_id=89277543,
            conversation_summary="Lead in qualification - insufficient information"
        )
    
    # Prepare comprehensive qualified data for broker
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
    
    conversation_summary = f"Client looking for {state.property_type or 'property'} with {state.bedrooms} bedrooms in {', '.join(state.neighborhoods)} with budget of ${state.budget_min:,.0f}".replace(",", ".")
    
    handoff_message = (
        "Perfect! 🎉 I'll connect you now with our specialist broker! "
        "He'll have all the information you shared and will reach out right away to help you find the perfect property! 🏡✨"
    )
    
    return HandoffResponse(
        message=handoff_message,
        qualified_data=qualified_data,
        success=True,
        crm_status="Qualified",
        kommo_status_id=89277547,
        conversation_summary=conversation_summary
    )

@app.get("/conversation/{phone_number}")
async def get_conversation(phone_number: str):
    state = state_manager.conversations.get(phone_number)
    if not state:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return state

@app.get("/admin/qualified-leads")
async def get_qualified_leads():
    """
    Admin endpoint to see all qualified leads waiting for handoff
    """
    qualified_leads = []
    
    for phone, state in state_manager.conversations.items():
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

@app.delete("/conversation/{phone_number}")
async def delete_conversation(phone_number: str):
    """
    Delete a conversation by phone number
    """
    if phone_number in state_manager.conversations:
        del state_manager.conversations[phone_number]
        return {"message": f"Conversation for {phone_number} deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Conversation not found")

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "service": "Nexon Conversational Bot",
        "active_conversations": len(state_manager.conversations)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)