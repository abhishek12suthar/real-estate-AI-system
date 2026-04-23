from models import ConversationState
from typing import Dict

class StateManager:
    def __init__(self):
        self.conversations: Dict[str, ConversationState] = {}
    
    def get_conversation(self, phone_number: str) -> ConversationState:
        if phone_number not in self.conversations:
            self.conversations[phone_number] = ConversationState(phone_number=phone_number)
        return self.conversations[phone_number]
    
    def update_conversation(self, phone_number: str, state: ConversationState):
        self.conversations[phone_number] = state
        return state