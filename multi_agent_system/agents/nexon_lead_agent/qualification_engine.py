from models import ConversationState, CRMStatus, LLMResponse, WorkflowType

class QualificationEngine:
    def should_qualify(self, state: ConversationState, llm_response: LLMResponse) -> bool:
        # Immediate handoff requests (Section 7.1, 7.2)
        if llm_response.workflow in {WorkflowType.VISIT_REQUEST, WorkflowType.HUMAN_REQUEST}:
            return True
        
        # Discard (Section 7.3)
        if llm_response.workflow == WorkflowType.DISCARD:
            return False
        
        # Scenario A: 3 essential fields (Section 5.2, 12.1)
        if state.workflow == WorkflowType.SCENARIO_A:
            return (len(state.neighborhoods) > 0 and 
                    state.bedrooms is not None and 
                    state.budget_min is not None)
        
        # Scenario B: Maintained interest after Q&A (Section 6.4, 12.2)
        if state.workflow == WorkflowType.SCENARIO_B:
            return state.message_count > 2  # Simple heuristic for now
        
        return False
    
    def update_state_with_extraction(self, state: ConversationState, extracted_data: dict) -> ConversationState:
        # Update state with newly extracted data
        if "neighborhoods" in extracted_data and extracted_data["neighborhoods"]:
            state.neighborhoods = extracted_data["neighborhoods"]
        if "bedrooms" in extracted_data:
            state.bedrooms = extracted_data["bedrooms"]
        if "budget_min" in extracted_data:
            state.budget_min = extracted_data["budget_min"]
        if "budget_max" in extracted_data:
            state.budget_max = extracted_data["budget_max"]
        if "property_type" in extracted_data:
            state.property_type = extracted_data["property_type"]
        if "purchase_goal" in extracted_data:
            state.purchase_goal = extracted_data["purchase_goal"]
        if "product_interest" in extracted_data:
            state.product_interest = extracted_data["product_interest"]
        if "minimum_footage" in extracted_data:
            state.minimum_footage = extracted_data["minimum_footage"]
            
        return state