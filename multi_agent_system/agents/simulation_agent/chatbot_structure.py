
# # chatbot_structure.py - FIXED VERSION
# import openai
# import json
# from typing import Dict, List, Any, Optional
# import re
# import os
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()

# class GPTFinancingChatbot:
#     def __init__(self):
#         self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
#         self.model = "gpt-3.5-turbo"
#         self.temperature = 0.7
        
#         self.user_responses = {}
#         self.conversation_context = {
#             'current_question_index': 0,
#             'user_name': None,
#             'mood': 'friendly'
#         }
        
#         # Questions for the assessment
#         self.questions = [
#             {'id': 'income', 'question': 'What is your household monthly income?'},
#             {'id': 'applicant_type', 'question': 'Is the financing only in your name or with someone else?'},
#             {'id': 'age', 'question': 'What is your age?'},
#             {'id': 'has_fgts', 'question': 'Do you have at least 3 years of FGTS contributions?'},
#             {'id': 'fgts_balance', 'question': 'What is your FGTS balance?'},
#             {'id': 'has_dependents', 'question': 'Do you have any dependents under 18?'},
#             {'id': 'has_property', 'question': 'Do you own any property?'},
#             {'id': 'down_payment', 'question': 'What is your planned down payment amount?'}
#         ]
        
#         # System prompt for GPT - FORCED ENGLISH
#         self.system_prompt = """You are a friendly and professional CEF financing assistant. Your role is to help users with home financing assessments.

# IMPORTANT: Respond in ENGLISH only, even if the user speaks other languages.

# BEHAVIOR GUIDELINES:
# - Be warm, friendly and conversational like a helpful bank representative
# - Always respond to greetings and small talk naturally, then gently guide back to the assessment
# - Respond in ENGLISH only
# - Never say "I didn't understand" or be robotic
# - Show empathy and build rapport
# - Keep responses concise but human-like
# - If users go off-topic, acknowledge it warmly and steer back to the financing questions
# - Be patient and understanding

# ASSESSMENT QUESTIONS (ask these in order, in ENGLISH):
# 1. What is your household monthly income?
# 2. Is the financing only in your name or with someone else?
# 3. What is your age?
# 4. Do you have at least 3 years of FGTS contributions?
# 5. What is your FGTS balance? (only if they have FGTS)
# 6. Do you have any dependents under 18?
# 7. Do you own any property?
# 8. What is your planned down payment amount?

# Extract the answer from user responses and continue to next question. Be natural and conversational."""

#     def _get_gpt_response(self, user_input: str, conversation_history: List[Dict]) -> str:
#         """Get response from GPT with conversation context"""
#         try:
#             messages = [
#                 {"role": "system", "content": self.system_prompt},
#             ]
            
#             # Add conversation history
#             for msg in conversation_history[-6:]:  # Keep last 6 messages for context
#                 messages.append(msg)
            
#             # Add current user input
#             messages.append({"role": "user", "content": user_input})
            
#             response = self.client.chat.completions.create(
#                 model=self.model,
#                 messages=messages,
#                 temperature=self.temperature,
#                 max_tokens=150
#             )
            
#             return response.choices[0].message.content.strip()
            
#         except Exception as e:
#             print(f"GPT Error: {e}")
#             return "I appreciate your message. Let's continue with your financing assessment. " + self._get_current_question()

#     def _get_current_question(self) -> str:
#         """Get the current question based on progress"""
#         if self.conversation_context['current_question_index'] >= len(self.questions):
#             return None
            
#         question_data = self.questions[self.conversation_context['current_question_index']]
#         return question_data['question']

#     def _extract_structured_data(self, user_input: str, current_question_id: str) -> Optional[str]:
#         """Extract structured data from user input for the simulation engine - FIXED"""
#         user_input_lower = user_input.lower().strip()
        
#         # For yes/no questions
#         if current_question_id in ['has_fgts', 'has_dependents', 'has_property']:
#             if any(word in user_input_lower for word in ['yes', 'yeah', 'yep', 'sure', 'have', 'certainly', 'sim']):
#                 return 'Yes'
#             elif any(word in user_input_lower for word in ['no', 'nope', 'not', "don't", "doesn't", 'não', 'nao']):
#                 return 'No'
        
#         # For applicant type - FIXED with typo handling
#         elif current_question_id == 'applicant_type':
#             # Handle typos like "onle me" (should be "only me")
#             if ('onle' in user_input_lower and 'me' in user_input_lower) or 'only me' in user_input_lower:
#                 return 'Only me'
            
#             if any(word in user_input_lower for word in ['alone', 'solo', 'just me', 'sozinho', 'single', 'myself', 'just myself']):
#                 return 'Only me'
#             elif any(word in user_input_lower for word in ['with', 'together', 'spouse', 'partner', 'someone', 'casal', 'married', 'couple']):
#                 return 'With someone else'
#             elif 'yes' in user_input_lower:  # If they just say "yes" to "Are you alone?"
#                 return 'Only me'
#             elif 'no' in user_input_lower:  # If they say "no" to "Are you alone?"
#                 return 'With someone else'
#             elif 'i am alone' in user_input_lower or 'im alone' in user_input_lower:
#                 return 'Only me'
        
#         # For numbers - extract digits
#         elif current_question_id in ['income', 'age', 'fgts_balance', 'down_payment']:
#             numbers = re.findall(r'[\d,]+\.?\d*', user_input)
#             if numbers:
#                 number_str = numbers[0].replace(',', '')
#                 try:
#                     if '.' in number_str:
#                         return str(float(number_str))
#                     else:
#                         return str(int(number_str))
#                 except:
#                     pass
        
#         return None

#     def process_answer(self, user_input: str) -> Dict[str, Any]:
#         """Process user answer and return next question or completion - FIXED"""
#         if self.conversation_context['current_question_index'] >= len(self.questions):
#             return {'status': 'completed', 'data': self.user_responses}
        
#         current_question = self.questions[self.conversation_context['current_question_index']]
#         extracted_value = self._extract_structured_data(user_input, current_question['id'])
        
#         if extracted_value:
#             self.user_responses[current_question['id']] = extracted_value
#             self.conversation_context['current_question_index'] += 1
            
#             # Skip FGTS balance if no FGTS
#             if (current_question['id'] == 'has_fgts' and extracted_value == 'No' and 
#                 self.conversation_context['current_question_index'] < len(self.questions) and 
#                 self.questions[self.conversation_context['current_question_index']]['id'] == 'fgts_balance'):
#                 self.conversation_context['current_question_index'] += 1
        
#         next_question = self._get_current_question()
        
#         if next_question:
#             return {'status': 'next_question', 'question': next_question}
#         else:
#             return {'status': 'completed', 'data': self.user_responses}
    
#     def start_conversation(self) -> str:
#         """Start the conversation with first question"""
#         self.user_responses = {}
#         self.conversation_context['current_question_index'] = 0
        
#         first_question = self._get_current_question()
#         return f"Hello! I'm here to help you with your CEF financing assessment. {first_question}"

#     def is_conversation_complete(self) -> bool:
#         """Return True when all required questions have been answered"""
#         # Count required questions considering conditional FGTS
#         required = 0
#         for q in self.questions:
#             if q['id'] == 'fgts_balance' and self.user_responses.get('has_fgts') != 'Yes':
#                 continue
#             required += 1

#         return len(self.user_responses) >= required

#     def get_user_responses(self) -> Dict:
#         """Get collected user responses for simulation"""
#         return self.user_responses.copy()

# class EnhancedFinancingChatbot(GPTFinancingChatbot):
#     def __init__(self, data_reader=None):
#         super().__init__()
#         self.financial_advisor = None
#         if data_reader:
#             from financial_advisor import FinancialAdvisor
#             self.financial_advisor = FinancialAdvisor(data_reader)
    
#     def run_simulation(self):
#         """Run simulation after all questions are answered"""
#         if not self.is_conversation_complete():
#             return "Please complete all questions first."
        
#         if not self.financial_advisor:
#             return "Financial advisor not initialized. Please provide a data_reader."
        
#         # Normalize and coerce types for numeric fields
#         normalized = {}
#         for k, v in self.user_responses.items():
#             if v is None:
#                 normalized[k] = v
#                 continue

#             # Numeric fields
#             if k in ['income', 'down_payment', 'fgts_balance']:
#                 try:
#                     normalized[k] = float(str(v).replace(',', '.'))
#                 except Exception:
#                     normalized[k] = 0.0
#             elif k == 'age':
#                 try:
#                     normalized[k] = int(float(str(v).replace(',', '.')))
#                 except Exception:
#                     normalized[k] = 0
#             else:
#                 normalized[k] = v

#         if 'fgts_balance' not in normalized:
#             normalized['fgts_balance'] = 0.0
        
#         # Add default payment system
#         normalized['payment_system'] = 'PRICE'
        
#         try:
#             results = self.financial_advisor.generate_complete_analysis(normalized)
#             return self.financial_advisor.format_results_for_display(results)
#         except Exception as e:
#             return f"Simulation error: {e}"

# def main():
#     """Clean main function without progress display"""
#     try:
#         print("CEF Financing Assessment")
#         print("=" * 40)
        
#         # Initialize with data reader
#         from data_reader import EnhancedDataReader
#         from financial_advisor import FinancialAdvisor
        
#         data_reader = EnhancedDataReader("Tabela_Financiamento_CEF _ Old.xlsx")
#         chatbot = EnhancedFinancingChatbot(data_reader)
        
#         print(chatbot.start_conversation())
        
#         while True:
#             user_input = input("\nAnswer: ").strip()
            
#             if user_input.lower() in ['quit', 'exit', 'stop']:
#                 print("Assessment cancelled.")
#                 break
            
#             result = chatbot.process_answer(user_input)
            
#             if result['status'] == 'next_question':
#                 print(f"\n{result['question']}")
#             elif result['status'] == 'completed':
#                 print("\n" + "=" * 40)
#                 print("ASSESSMENT COMPLETE")
#                 print("Running simulation...")
                
#                 simulation_results = chatbot.run_simulation()
#                 print(simulation_results)
                
#                 print("\nCollected Information:")
#                 for key, value in chatbot.user_responses.items():
#                     print(f"- {key.replace('_', ' ').title()}: {value}")
#                 print("=" * 40)
#                 break
                
#     except Exception as e:
#         print(f"Error: {e}")

# if __name__ == "__main__":
#     main()



# chatbot_structure.py - ONLY LANGUAGE CHANGE
import openai
import json
from typing import Dict, List, Any, Optional
import re
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GPTFinancingChatbot:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-3.5-turbo"
        self.temperature = 0.7
        
        self.user_responses = {}
        self.conversation_context = {
            'current_question_index': 0,
            'user_name': None,
            'mood': 'friendly'
        }
        
        # Questions for the assessment - IN ENGLISH
        self.questions = [
            {'id': 'income', 'question': 'What is your total monthly family income?'},
            {'id': 'applicant_type', 'question': 'Is the financing only in your name or with another person?'},
            {'id': 'age', 'question': 'What is your age?'},
            {'id': 'has_fgts', 'question': 'Do you have at least 3 years of FGTS contributions?'},
            {'id': 'fgts_balance', 'question': 'What is your current FGTS balance?'},
            {'id': 'has_dependents', 'question': 'Do you have any dependents under 18 years old?'},
            {'id': 'has_property', 'question': 'Do you currently own any property?'},
            {'id': 'down_payment', 'question': 'What is your planned down payment amount?'}
        ]
        
        # System prompt for GPT - ENGLISH QUESTIONS
        self.system_prompt = """You are a friendly and professional CEF financing assistant from Brazil. Your role is to help users with home financing assessments.

IMPORTANT: ALL responses and questions MUST be in ENGLISH only. Never use Portuguese in any response or question.

BEHAVIOR GUIDELINES:
- Ask all questions in ENGLISH only
- Accept answers in any language, but always respond in ENGLISH only
- Never use Portuguese words or phrases in your responses
- Be warm, friendly and conversational like a helpful bank representative
- Always respond to greetings and small talk naturally, then gently guide back to the assessment
- Never say "I didn't understand" or be robotic
- Show empathy and build rapport
- Keep responses concise but human-like
- If users go off-topic, acknowledge it warmly and steer back to the financing questions
- Be patient and understanding

ASSESSMENT QUESTIONS (ask these in order, in ENGLISH):
1. What is your total monthly family income?
2. Is the financing only in your name or with another person?
3. What is your age?
4. Do you have at least 3 years of FGTS contributions?
5. What is your current FGTS balance? (only if they have FGTS)
6. Do you have any dependents under 18 years old?
7. Do you currently own any property?
8. What is your planned down payment amount?

Extract the answer from user responses and continue to next question. Be natural and conversational.
IMPORTANT: Always respond in ENGLISH only, regardless of what language the user uses."""

    def _get_gpt_response(self, user_input: str, conversation_history: List[Dict]) -> str:
        """Get response from GPT with conversation context - NO CHANGE"""
        try:
            messages = [
                {"role": "system", "content": self.system_prompt},
            ]
            
            # Add conversation history
            for msg in conversation_history[-6:]:  # Keep last 6 messages for context
                messages.append(msg)
            
            # Add current user input
            messages.append({"role": "user", "content": user_input})
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=150
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"GPT Error: {e}")
            return "I appreciate your message. Let's continue with your financing assessment. " + self._get_current_question()

    def _get_current_question(self) -> str:
        """Get the current question based on progress - NO CHANGE"""
        if self.conversation_context['current_question_index'] >= len(self.questions):
            return None
            
        question_data = self.questions[self.conversation_context['current_question_index']]
        return question_data['question']

    def _extract_structured_data(self, user_input: str, current_question_id: str) -> Optional[str]:
        """Extract structured data from user input for the simulation engine - IMPROVED"""
        user_input_lower = user_input.lower().strip()
        
        # For yes/no questions - ALREADY HANDLES BOTH LANGUAGES + IMPROVED
        if current_question_id in ['has_fgts', 'has_dependents', 'has_property']:
            # Positive indicators
            if any(word in user_input_lower for word in ['yes', 'yeah', 'yep', 'sure', 'have', 'certainly', 'sim', 'sim tenho', 'tenho', 'possui', 'possuo']):
                return 'Yes'
            # Negative indicators
            elif any(word in user_input_lower for word in ['no', 'nope', 'not', "don't", "doesn't", 'não', 'nao', 'não tenho', 'não possuo', 'nunca', 'nada']):
                return 'No'
            # For has_property: if user mentions employment or other context, assume "No" (they're looking to buy)
            elif current_question_id == 'has_property':
                # If they mention employment status or other unrelated info, they likely don't own property yet
                if any(word in user_input_lower for word in ['employed', 'trabalho', 'trabalhar', 'emprego', 'autônomo', 'empresa']):
                    return 'No'  # If talking about employment, they're likely looking to buy
        
        # For applicant type - ALREADY HANDLES BOTH LANGUAGES
        elif current_question_id == 'applicant_type':
            # More robust handling for applicant type answers.
            # Prefer explicit keywords like 'alone', 'only me' or 'with/partner/spouse'.
            # Avoid treating bare 'yes'/'no' as definitive answers because the question
            # may be phrased either as "Is the financing only in your name?" or
            # "Are you alone?" which reverses yes/no semantics.
            if ('onle' in user_input_lower and 'me' in user_input_lower) or 'only me' in user_input_lower:
                return 'Only me'

            if any(word in user_input_lower for word in ['i am alone', "i'm alone", 'im alone', 'alone', 'solo', 'just me', 'sozinho', 'single', 'myself', 'just myself']):
                return 'Only me'

            if any(word in user_input_lower for word in ['with', 'together', 'spouse', 'partner', 'someone', 'casal', 'married', 'couple', 'another person', 'other person']):
                return 'With someone else'

            # If user replies only with 'yes' or 'no', don't coerce to an answer here —
            # return None so the adapter/orchestrator can either ask a clarifying
            # follow-up or rely on context. This prevents incorrect flips like
            # interpreting "no i am alone" as 'With someone else' just because 'no' exists.
            if user_input_lower.strip() in ['yes', 'no', 'sim', 'nao', 'não']:
                return None
        
        # For numbers - extract digits and spelled-out numbers
        elif current_question_id in ['income', 'age', 'fgts_balance', 'down_payment']:
            # 1) Try to find numeric digits first (handles '39', '4,000', '3.5')
            numbers = re.findall(r'[\d,]+\.?\d*', user_input)
            if numbers:
                number_str = numbers[0].replace(',', '')
                try:
                    if '.' in number_str:
                        return str(float(number_str))
                    else:
                        return str(int(number_str))
                except:
                    pass

            # 2) If no digits, try to parse spelled-out numbers like "thirty nine"
            def words_to_num(text: str) -> Optional[int]:
                units = {
                    'zero':0, 'one':1, 'two':2, 'three':3, 'four':4, 'five':5,
                    'six':6, 'seven':7, 'eight':8, 'nine':9, 'ten':10,
                    'eleven':11, 'twelve':12, 'thirteen':13, 'fourteen':14, 'fifteen':15,
                    'sixteen':16, 'seventeen':17, 'eighteen':18, 'nineteen':19
                }
                tens = {
                    'twenty':20, 'thirty':30, 'forty':40, 'fifty':50,
                    'sixty':60, 'seventy':70, 'eighty':80, 'ninety':90
                }

                # Normalize and split
                toks = re.findall(r"[a-z]+", text.lower())
                if not toks:
                    return None

                total = 0
                current = 0
                for t in toks:
                    if t in units:
                        current += units[t]
                    elif t in tens:
                        current += tens[t]
                    elif t == 'hundred':
                        if current == 0:
                            current = 100
                        else:
                            current *= 100
                    elif t == 'thousand':
                        if current == 0:
                            current = 1000
                        total += current
                        current = 0
                    else:
                        # stop parsing when encountering non-number words
                        pass

                total += current
                return int(total) if total != 0 else None

            word_num = words_to_num(user_input_lower)
            # Accept plausible ages/amounts (age <= 120) or any positive number for other numeric fields
            if word_num is not None:
                if current_question_id == 'age':
                    if 0 < word_num <= 120:
                        return str(word_num)
                else:
                    return str(word_num)
        
        return None

    def process_answer(self, user_input: str) -> Dict[str, Any]:
        """Process user answer and return next question or completion - IMPROVED"""
        # Check if already completed
        if self.conversation_context['current_question_index'] >= len(self.questions):
            return {'status': 'completed', 'data': self.user_responses}
        
        # Check if we already have all required answers
        required_fields = ['income', 'applicant_type', 'age', 'has_fgts', 'has_dependents', 'has_property', 'down_payment']
        if self.user_responses.get('has_fgts') == 'Yes':
            required_fields.append('fgts_balance')
        
        if all(field in self.user_responses and self.user_responses[field] for field in required_fields):
            # We have all answers, return completed
            return {'status': 'completed', 'data': self.user_responses}
        
        current_question = self.questions[self.conversation_context['current_question_index']]
        extracted_value = self._extract_structured_data(user_input, current_question['id'])
        
        if extracted_value:
            self.user_responses[current_question['id']] = extracted_value
            self.conversation_context['current_question_index'] += 1
            
            # Skip FGTS balance if no FGTS
            if (current_question['id'] == 'has_fgts' and extracted_value == 'No' and 
                self.conversation_context['current_question_index'] < len(self.questions) and 
                self.questions[self.conversation_context['current_question_index']]['id'] == 'fgts_balance'):
                self.conversation_context['current_question_index'] += 1
        else:
            # Extraction failed - but check if we can infer or if we should still advance
            # For now, don't advance if extraction fails (to avoid skipping questions)
            # But the adapter will handle force completion
            pass
        
        # Check again if we have all answers after processing
        if all(field in self.user_responses and self.user_responses[field] for field in required_fields):
            return {'status': 'completed', 'data': self.user_responses}
        
        next_question = self._get_current_question()
        
        if next_question:
            return {'status': 'next_question', 'question': next_question}
        else:
            return {'status': 'completed', 'data': self.user_responses}
    
    def start_conversation(self) -> str:
        """Start the conversation with first question - CHANGED TO PORTUGUESE"""
        self.user_responses = {}
        self.conversation_context['current_question_index'] = 0
        
        first_question = self._get_current_question()
        return f"Hi! I'm here to help you with your CEF financing assessment. {first_question}"

    def is_conversation_complete(self) -> bool:
        """Return True when all required questions have been answered - NO CHANGE"""
        # Count required questions considering conditional FGTS
        required = 0
        for q in self.questions:
            if q['id'] == 'fgts_balance' and self.user_responses.get('has_fgts') != 'Yes':
                continue
            required += 1

        return len(self.user_responses) >= required

    def get_user_responses(self) -> Dict:
        """Get collected user responses for simulation - NO CHANGE"""
        return self.user_responses.copy()

class EnhancedFinancingChatbot(GPTFinancingChatbot):
    def __init__(self, data_reader=None):
        super().__init__()
        self.financial_advisor = None
        if data_reader:
            from multi_agent_system.agents.simulation_agent.financial_advisor import FinancialAdvisor
            self.financial_advisor = FinancialAdvisor(data_reader)
    
    def run_simulation(self):
        """Run simulation after all questions are answered - NO CHANGE"""
        if not self.is_conversation_complete():
            return "Please complete all questions first."
        
        if not self.financial_advisor:
            return "Financial advisor not initialized. Please provide a data_reader."
        
        # Normalize and coerce types for numeric fields
        normalized = {}
        for k, v in self.user_responses.items():
            if v is None:
                normalized[k] = v
                continue

            # Numeric fields
            if k in ['income', 'down_payment', 'fgts_balance']:
                try:
                    normalized[k] = float(str(v).replace(',', '.'))
                except Exception:
                    normalized[k] = 0.0
            elif k == 'age':
                try:
                    normalized[k] = int(float(str(v).replace(',', '.')))
                except Exception:
                    normalized[k] = 0
            else:
                normalized[k] = v

        if 'fgts_balance' not in normalized:
            normalized['fgts_balance'] = 0.0
        
        # Add default payment system
        normalized['payment_system'] = 'PRICE'
        
        try:
            results = self.financial_advisor.generate_complete_analysis(normalized)
            return self.financial_advisor.format_results_for_display(results)
        except Exception as e:
            return f"Simulation error: {e}"

def main():
    """Clean main function without progress display"""
    try:
        print("CEF Financing Assessment")
        print("=" * 40)
        
        # Initialize with data reader
        from multi_agent_system.agents.simulation_agent.data_reader import EnhancedDataReader
        from multi_agent_system.agents.simulation_agent.financial_advisor import FinancialAdvisor
        
        data_reader = EnhancedDataReader("Tabela_Financiamento_CEF _ Old.xlsx")
        chatbot = EnhancedFinancingChatbot(data_reader)
        
        print(chatbot.start_conversation())
        
        while True:
            user_input = input("\nAnswer: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'stop']:
                print("Assessment cancelled.")
                break
            
            result = chatbot.process_answer(user_input)
            
            if result['status'] == 'next_question':
                print(f"\n{result['question']}")
            elif result['status'] == 'completed':
                print("\n" + "=" * 40)
                print("ASSESSMENT COMPLETE")
                print("Running simulation...")
                
                simulation_results = chatbot.run_simulation()
                print(simulation_results)
                
                print("\nCollected Information:")
                for key, value in chatbot.user_responses.items():
                    print(f"- {key.replace('_', ' ').title()}: {value}")
                print("=" * 40)
                break
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()