
# from pydantic import BaseModel, Field
# from typing import List, Optional, Dict, Any
# from enum import Enum

# class WorkflowType(str, Enum):
#     SCENARIO_A = "scenario_a"
#     SCENARIO_B = "scenario_b"
#     VISIT_REQUEST = "visit_request"
#     HUMAN_REQUEST = "human_request"
#     DISCARD = "discard"

# class CRMStatus(str, Enum):
#     IN_PROGRESS = "in_progress"
#     QUALIFIED = "qualified"
#     VISIT_SCHEDULED = "visit_scheduled"
#     DISCARDED = "discarded"

# class ConversationState(BaseModel):
#     phone_number: str
#     workflow: WorkflowType = WorkflowType.SCENARIO_A
#     persona: str = "gaby"
    
#     # Essential fields for qualification
#     neighborhoods: List[str] = Field(default_factory=list)
#     bedrooms: Optional[int] = None
#     budget_min: Optional[float] = None
#     budget_max: Optional[float] = None
    
#     # Additional profile fields
#     property_type: Optional[str] = None
#     minimum_footage: Optional[int] = None
#     purchase_goal: Optional[str] = None
#     product_interest: Optional[str] = None
    
#     # Conversation tracking
#     message_count: int = 0
#     conversation_history: List[Dict[str, Any]] = Field(default_factory=list)
#     status: CRMStatus = CRMStatus.IN_PROGRESS
#     discard_reason: Optional[str] = None

# class LLMResponse(BaseModel):
#     response_message: str
#     extracted_data: Dict[str, Any]
#     workflow: WorkflowType
#     crm_action: Optional[str] = None
#     should_handoff: bool = False
    
#     crm_status: str = "in_progress"
#     kommo_status_id: Optional[int] = None
#     qualified_data: Dict[str, Any] = Field(default_factory=dict)
#     conversation_summary: Optional[str] = None

# class ChatRequest(BaseModel):
#     phone_number: str
#     message: str

# class ChatResponse(BaseModel):
#     bot_response: str
#     extracted_data: Dict[str, Any]
#     current_workflow: str
#     qualification_status: str
#     should_handoff: bool
#     is_qualified: bool = False

# class HandoffResponse(BaseModel):
#     message: str
#     qualified_data: Dict[str, Any]
#     success: bool

#     crm_status: str
#     kommo_status_id: Optional[int] = None
#     conversation_summary: Optional[str] = None

    

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class WorkflowType(str, Enum):
    SCENARIO_A = "scenario_a"
    SCENARIO_B = "scenario_b"
    VISIT_REQUEST = "visit_request"
    HUMAN_REQUEST = "human_request"
    DISCARD = "discard"

class CRMStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    QUALIFIED = "qualified"
    VISIT_SCHEDULED = "visit_scheduled"
    DISCARDED = "discarded"

class ConversationState(BaseModel):
    phone_number: str
    workflow: WorkflowType = WorkflowType.SCENARIO_A
    persona: str = "gaby"
    
    # Essential fields for qualification
    neighborhoods: List[str] = Field(default_factory=list)
    bedrooms: Optional[int] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    
    # Additional profile fields
    property_type: Optional[str] = None
    minimum_footage: Optional[int] = None
    purchase_goal: Optional[str] = None
    product_interest: Optional[str] = None
    
    # Conversation tracking
    message_count: int = 0
    conversation_history: List[Dict[str, Any]] = Field(default_factory=list)
    status: CRMStatus = CRMStatus.IN_PROGRESS
    discard_reason: Optional[str] = None

class LLMResponse(BaseModel):
    response_message: str
    extracted_data: Dict[str, Any]
    workflow: WorkflowType
    crm_action: Optional[str] = None
    should_handoff: bool = False
    # NEW FIELDS:
    crm_status: str = "in_progress"
    kommo_status_id: Optional[int] = None
    qualified_data: Dict[str, Any] = Field(default_factory=dict)
    conversation_summary: Optional[str] = None

class ChatRequest(BaseModel):
    phone_number: str
    message: str

class ChatResponse(BaseModel):
    bot_response: str
    extracted_data: Dict[str, Any]
    current_workflow: str
    qualification_status: str
    should_handoff: bool
    is_qualified: bool = False
    # NEW FIELDS:
    crm_status: str = "in_progress"
    kommo_status_id: Optional[int] = None
    qualified_data: Dict[str, Any] = Field(default_factory=dict)
    conversation_summary: Optional[str] = None

class HandoffResponse(BaseModel):
    message: str
    qualified_data: Dict[str, Any]
    success: bool
    # NEW FIELDS:
    crm_status: str
    kommo_status_id: Optional[int] = None
    conversation_summary: Optional[str] = None