

# import random
# from datetime import datetime
# import os
# import openai
# import json
# import re
# from datetime import datetime, timedelta
# from typing import Optional, List, Dict, Any
# from models import LLMResponse, WorkflowType, ConversationState, CRMStatus
# from dotenv import load_dotenv

# load_dotenv()

# class LLMService:
#     """
#     COMPLETE Nexon Conversational Agent - FULL PDF IMPLEMENTATION
#     """

#     def __init__(self):
#         self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
#         # Initialize all PDF-based configurations
#         self._init_neighborhoods()
#         self._init_knowledge_base()
#         self._init_workflow_configs()
#         self._init_crm_mappings()
        
#         # Follow-up tracking
#         self.follow_up_attempts = {}

#     def _init_neighborhoods(self):
#         """Initialize São Paulo neighborhoods database"""
#         self.neighborhoods_db = {
#             "jardins": "Jardins", "itaim": "Itaim Bibi", "moema": "Moema", 
#             "pinheiros": "Pinheiros", "vila olímpia": "Vila Olímpia", 
#             "vila madalena": "Vila Madalena", "brooklin": "Brooklin", 
#             "morumbi": "Morumbi", "perdizes": "Perdizes", 
#             "alto de pinheiros": "Alto de Pinheiros", "centro": "Centro",
#             "vila mariana": "Vila Mariana", "consolação": "Consolação", 
#             "liberdade": "Liberdade", "santo amaro": "Santo Amaro",
#             "campo belo": "Campo Belo", "ipiranga": "Ipiranga",
#             "lapa": "Lapa", "butantã": "Butantã", "tatuapé": "Tatuapé"
#         }

#     def _init_knowledge_base(self):
#         """Initialize real estate knowledge base from PDF"""
#         self.knowledge_base = {
#             "financiamento": "Na Nexon, trabalhamos com todas as linhas de financiamento: SFH, SFI, e crédito privado. Nosso corretor especialista pode analisar seu perfil e indicar a melhor opção!",
#             "documentação": "A documentação básica inclui RG, CPF, comprovante de renda e residência. Para análise mais precisa, nosso corretor pode detalhar conforme seu caso específico.",
#             "tempo de compra": "O processo geralmente leva de 30 a 60 dias, dependendo do financiamento e documentação. Cada caso é único!",
#             "entrada": "A entrada mínima varia conforme o financiamento, mas geralmente fica entre 20% a 30% do valor do imóvel.",
#             "taxa de juros": "As taxas variam conforme o banco e seu perfil. Nosso especialista pode simular as melhores condições para você!",
#             "reforma": "Todos nossos imóveis são entregues em ótimas condições, mas se precisar de reformas, podemos conectar você com parceiros confiáveis!",
#             "mudança": "Temos parcerias com empresas de mudança para facilitar sua transição para o novo lar!",
#             "condomínio": "Os valores de condomínio variam por imóvel e incluem diferentes benefícios. Posso verificar as opções que mais se adequam ao seu perfil!",
#             "itbi": "O ITBI é um imposto municipal pago na compra do imóvel, geralmente em torno de 2% a 5% do valor venal. Nosso corretor pode calcular o valor exato!",
#             "escritura": "A escritura é o documento que formaliza a compra e é registrada no cartório. Acompanhamos todo o processo para você!",
#             "visita": "Podemos agendar visitas conforme sua disponibilidade! Quais dias e horários funcionam melhor para você?",
#             "zona": "Trabalhamos em todas as zonas de São Paulo: Centro Expandido, Zona Sul, Zona Oeste, Zona Leste e Zona Norte.",
#             "seguro": "Oferecemos opções de seguro fiança e seguro residencial através de nossos parceiros!",
#             "garantia": "Todos nossos empreendimentos possuem garantia construtora e seguem as normas técnicas."
#         }

#     def _init_workflow_configs(self):
#         """Initialize workflow configurations from PDF"""
#         self.workflow_configs = {
#             WorkflowType.SCENARIO_A: {
#                 "name": "Undefined Product Flow",
#                 "essential_fields": ["neighborhoods", "bedrooms", "budget_min"],
#                 "optional_fields": ["property_type", "minimum_footage", "purchase_goal"],
#                 "questions_order": [
#                     "neighborhoods",
#                     "property_type_bedrooms",  # Combined question
#                     "minimum_footage", 
#                     "purchase_goal",
#                     "budget"
#                 ]
#             },
#             WorkflowType.SCENARIO_B: {
#                 "name": "Defined Product Flow",
#                 "essential_fields": ["product_interest"],
#                 "optional_fields": ["bedrooms", "purchase_goal", "budget_min"],
#                 "validate_profile": True
#             },
#             WorkflowType.VISIT_REQUEST: {
#                 "name": "Visit Request",
#                 "questions": ["visit_availability"]
#             },
#             WorkflowType.HUMAN_REQUEST: {
#                 "name": "Human Request",
#                 "immediate_handoff": True
#             },
#             WorkflowType.DISCARD: {
#                 "name": "Discard",
#                 "reasons": [
#                     "already_bought",
#                     "no_financial_conditions", 
#                     "not_interested",
#                     "just_browsing",
#                     "gave_up",
#                     "missing_documentation",
#                     "supplier_broker",
#                     "no_response"
#                 ]
#             }
#         }

#     def _init_crm_mappings(self):
#         """Initialize CRM status mappings from PDF Section 13.2"""
#         self.crm_status_map = {
#             "Pronto para IA": 89277543,
#             "Qualificado": 89277547,
#             "Visita agendada (IA)": 89277551,
#             "Não responde": 96209107,
#             "Perdido (Descartados)": 143
#         }
        
#         self.field_mappings = {
#             "empresa_responsavel": "Responsible Company",
#             "lead_source": "Lead Source", 
#             "produto_de_interesse": "Product Interest",
#             "bairros_de_interesse": "Neighborhood(s) of Interest",
#             "numero_de_dormitorios": "Number of Bedrooms",
#             "metragem_minima_desejada": "Minimum Desired Footage",
#             "orcamento": "Budget",
#             "objetivo_compra": "Purchase Goal",
#             "preferencias_imovel": "Property Preferences",
#             "tipo_imovel": "Property Type"
#         }

#     def _get_mock_crm_data(self, phone_number: str) -> dict:
#         """Enhanced mock CRM data with all PDF fields"""
#         return {
#             "empresa_responsavel": "Nexon",  # Section 2: Agent Routing
#             "lead_source": "CTWA",  # Section 3: Initial Approach Rules
#             "produto_de_interesse": "",  # Section 4: Script Routing
#             "bairros_de_interesse": [],
#             "numero_de_dormitorios": None,
#             "metragem_minima_desejada": None,
#             "orcamento": None,
#             "objetivo_compra": None,
#             "preferencias_imovel": None,
#             "tipo_imovel": None,
#             "resumo": "",  # Section 11.3: RESUMO field
#             "last_contact": None,
#             "follow_up_count": 0
#         }

#     def _get_scenario(self, crm_data: dict, state: ConversationState) -> WorkflowType:
#         """Determine scenario based on CRM data (Section 4, 12)"""
#         if state.workflow in [WorkflowType.VISIT_REQUEST, WorkflowType.HUMAN_REQUEST, WorkflowType.DISCARD]:
#             return state.workflow
        
#         # Check RESUMO field first (Anti-reset - Section 11.3)
#         if crm_data.get("resumo") and len(crm_data["resumo"]) > 0:
#             # Has history - continue existing conversation
#             if "visita" in crm_data["resumo"].lower():
#                 return WorkflowType.VISIT_REQUEST
#             elif any(word in crm_data["resumo"].lower() for word in ["produto", "empreendimento"]):
#                 return WorkflowType.SCENARIO_B
        
#         # Check product interest (Section 4)
#         if crm_data["produto_de_interesse"] and len(crm_data["produto_de_interesse"]) > 0:
#             return WorkflowType.SCENARIO_B
        
#         return WorkflowType.SCENARIO_A

#     def _check_anti_reset(self, crm_data: dict, state: ConversationState) -> bool:
#         """Check if we should reset greeting (Section 11.3)"""
#         if state.message_count == 1 and crm_data.get("resumo") and len(crm_data["resumo"]) > 50:
#             # Has existing conversation history - don't reset
#             return False
#         return True

#     def _get_initial_greeting(self, crm_data: dict, state: ConversationState) -> str:
#         """Get initial greeting based on lead source (Section 3)"""
#         if not self._check_anti_reset(crm_data, state):
#             # Anti-reset: Don't repeat greeting if history exists
#             return ""
        
#         if crm_data.get("lead_source") == "Forms":
#             # HSM template message
#             return "Olá! Sou a Gaby, assistente da Nexon. Minha função é agilizar seu atendimento e já conectar você ao corretor ideal."
#         else:
#             # CTWA or other - conversational tone
#             return "Olá! Sou a Gaby da Nexon! 🏡\nComo posso te ajudar a encontrar o imóvel perfeito hoje?"

#     def _extract_data_comprehensive(self, user_message: str, state: ConversationState) -> dict:
#         """Comprehensive data extraction for all PDF fields"""
#         extracted = {}
#         text_lower = user_message.lower()
        
#         # 1. Extract neighborhoods (Section 13.1)
#         neighborhoods = []
#         for key, display_name in self.neighborhoods_db.items():
#             if key in text_lower:
#                 neighborhoods.append(display_name)
        
#         # Also look for neighborhood mentions with different patterns
#         neighborhood_patterns = [
#             r'(?:no|na|em)\s+(jardins|itaim|moema|pinheiros|vila\s+\w+|brooklin|morumbi)',
#             r'(?:bairro|regi[ãa]o|zona)\s+(?:do|da|de)?\s*(\w+\s*\w*)'
#         ]
        
#         for pattern in neighborhood_patterns:
#             matches = re.findall(pattern, text_lower)
#             for match in matches:
#                 if isinstance(match, tuple):
#                     match = match[0]
#                 normalized = match.strip().lower()
#                 if normalized in self.neighborhoods_db:
#                     neighborhoods.append(self.neighborhoods_db[normalized])
        
#         if neighborhoods:
#             extracted["neighborhoods"] = list(set(neighborhoods))  # Remove duplicates
        
#         # 2. Extract bedrooms (Section 13.1)
#         bedroom_patterns = [
#             r'(\d+)\s*(?:quartos?|dormit[óo]rios?|dorms?)',
#             r'(?:um|uma|dois|duas|três|tr[êe]s|quatro|cinco|seis)\s+(?:quarto|quartos|dormit[óo]rio|dormit[óo]rios)',
#             r'(\d+)\s*(?:su[íi]tes?|banheiros?)'
#         ]
        
#         for pattern in bedroom_patterns:
#             match = re.search(pattern, text_lower)
#             if match:
#                 text = match.group(1) if match.groups() else match.group(0)
#                 num_map = {
#                     "um": 1, "uma": 1, "dois": 2, "duas": 2, 
#                     "três": 3, "três": 3, "quatro": 4, "cinco": 5, "seis": 6
#                 }
#                 if text.isdigit():
#                     extracted["bedrooms"] = int(text)
#                     break
#                 elif text.lower() in num_map:
#                     extracted["bedrooms"] = num_map[text.lower()]
#                     break
        
#         # 3. Extract budget with multiple patterns (Section 13.1)
#         budget_found = False
        
#         # Pattern 1: R$ 900.000 or R$900.000
#         pattern1 = r'r\$\s*(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)'
#         match = re.search(pattern1, text_lower)
#         if match:
#             try:
#                 value_text = match.group(1).replace('.', '').replace(',', '.')
#                 value = float(value_text)
#                 extracted["budget_min"] = int(value)
#                 extracted["budget_max"] = int(value * 1.1)
#                 budget_found = True
#             except:
#                 pass
        
#         # Pattern 2: 900 mil, 1 milhão, etc.
#         if not budget_found:
#             pattern2 = r'(\d+(?:[.,]\d+)?)\s*(mil|milh[oõaã]o|milh[oõ]es|k|m)\s*(?:reais)?'
#             match = re.search(pattern2, text_lower)
#             if match:
#                 try:
#                     value = float(match.group(1).replace(',', '.'))
#                     multiplier_text = match.group(2).lower()
                    
#                     if 'mil' in multiplier_text or 'k' in multiplier_text:
#                         value *= 1000
#                     elif 'milh' in multiplier_text or 'm' in multiplier_text:
#                         value *= 1000000
                    
#                     extracted["budget_min"] = int(value)
#                     extracted["budget_max"] = int(value * 1.1)
#                     budget_found = True
#                 except:
#                     pass
        
#         # Pattern 3: Numbers that look like budgets
#         if not budget_found:
#             large_numbers = re.findall(r'\b(\d{4,7})\b', text_lower.replace('.', ''))
#             if large_numbers:
#                 try:
#                     largest = max([int(num) for num in large_numbers])
#                     if 50000 <= largest <= 10000000:  # Reasonable budget range
#                         extracted["budget_min"] = largest
#                         extracted["budget_max"] = int(largest * 1.1)
#                 except:
#                     pass
        
#         # 4. Extract property type (Section 13.1)
#         if any(word in text_lower for word in ["apartamento", "apto", "apartment", "apt"]):
#             extracted["property_type"] = "apartamento"
#         elif any(word in text_lower for word in ["casa", "house", "sobrado", "townhouse", "vivenda"]):
#             extracted["property_type"] = "casa"
#         elif any(word in text_lower for word in ["studio", "estúdio", "estudio"]):
#             extracted["property_type"] = "studio"
#         elif any(word in text_lower for word in ["cobertura", "penthouse", "duplex"]):
#             extracted["property_type"] = "cobertura"
#         elif any(word in text_lower for word in ["kitnet", "kitinete"]):
#             extracted["property_type"] = "kitnet"
        
#         # 5. Extract minimum footage (Section 13.1)
#         footage_patterns = [
#             r'(\d+)\s*(?:m²|m2|metros?|m\s*²|m\s*2)',
#             r'(\d+)\s*(?:metros?\s+quadrados?|m\s*quadrados?)',
#             r'(\d+)\s*(?:m\s*de\s+[áa]rea|área\s+de\s+\d+\s*m)'
#         ]
        
#         for pattern in footage_patterns:
#             match = re.search(pattern, text_lower)
#             if match:
#                 try:
#                     extracted["minimum_footage"] = int(match.group(1))
#                     break
#                 except:
#                     continue
        
#         # 6. Extract purchase goal (Section 13.1)
#         if any(word in text_lower for word in ["morar", "moradia", "viver", "residir", "habitar"]):
#             extracted["purchase_goal"] = "moradia"
#         elif any(word in text_lower for word in ["investimento", "investir", "alugar", "renda", "retorno"]):
#             extracted["purchase_goal"] = "investimento"
#         elif any(word in text_lower for word in ["veraneio", "férias", "fim de semana"]):
#             extracted["purchase_goal"] = "lazer"
        
#         # 7. Extract product interest (Section 4)
#         product_keywords = ["empreendimento", "projeto", "condomínio", "residencial", "torre"]
#         for keyword in product_keywords:
#             if keyword in text_lower:
#                 # Extract the product name
#                 words = text_lower.split()
#                 for i, word in enumerate(words):
#                     if word == keyword and i + 1 < len(words):
#                         extracted["product_interest"] = words[i + 1].capitalize()
#                         break
        
#         # 8. Extract discard reasons (Section 7.3)
#         discard_patterns = {
#             "already_bought": [r'já comprei', r'já adquiri', r'já fechei'],
#             "no_financial_conditions": [r'sem condi[çc][õo]es', r'não tenho dinheiro', r'sem grana'],
#             "not_interested": [r'não estou interessado', r'não quero', r'sem interesse'],
#             "just_browsing": [r'só pesquisando', r'só olhando', r'apenas curios'],
#             "gave_up": [r'desisti', r'abandonei', r'deixei para lá'],
#             "missing_documentation": [r'sem documento', r'sem papelada', r'documentação incompleta'],
#             "supplier_broker": [r'sou corretor', r'sou fornecedor', r'trabalho no ramo']
#         }
        
#         for reason, patterns in discard_patterns.items():
#             for pattern in patterns:
#                 if re.search(pattern, text_lower):
#                     extracted["discard_reason"] = reason
#                     break
        
#         # 9. Extract visit intent (Section 7.1)
#         visit_keywords = ["visita", "tour", "conhecer", "agendar", "marcar", "ver pessoalmente"]
#         if any(keyword in text_lower for keyword in visit_keywords):
#             extracted["visit_intent"] = True
#             # Extract days/times if mentioned
#             time_patterns = [
#                 r'(segunda|ter[cç]a|quarta|quinta|sexta|s[áa]bado|domingo)',
#                 r'(\d{1,2})h(?:\s*[àa]\s*(\d{1,2})h)?',
#                 r'(manh[ãa]|tarde|noite)'
#             ]
#             availability = []
#             for pattern in time_patterns:
#                 matches = re.findall(pattern, text_lower)
#                 if matches:
#                     availability.extend(matches)
#             if availability:
#                 extracted["availability"] = availability
        
#         # 10. Extract human request (Section 7.2)
#         human_keywords = ["humano", "pessoa", "atendente", "corretor", "especialista", "falar com alguém"]
#         if any(keyword in text_lower for keyword in human_keywords):
#             extracted["human_request"] = True
        
#         return extracted

#     def _check_qualification_criteria(self, state: ConversationState, workflow: WorkflowType) -> bool:
#         """Check qualification criteria based on workflow (Section 12)"""
        
#         if workflow == WorkflowType.SCENARIO_A:
#             # Scenario A: 3 essential fields (Section 5.2)
#             return (len(state.neighborhoods) > 0 and 
#                     state.bedrooms is not None and 
#                     state.budget_min is not None)
        
#         elif workflow == WorkflowType.SCENARIO_B:
#             # Scenario B: Maintained interest after Q&A (Section 6.4)
#             # At least 3 messages and product interest is set
#             return (state.message_count >= 3 and 
#                     state.product_interest is not None)
        
#         elif workflow == WorkflowType.VISIT_REQUEST:
#             # Visit request qualifies immediately (Section 7.1)
#             return True
        
#         elif workflow == WorkflowType.HUMAN_REQUEST:
#             # Human request qualifies immediately (Section 7.2)
#             return True
        
#         elif workflow == WorkflowType.DISCARD:
#             # Discard doesn't qualify (Section 7.3)
#             return False
        
#         return False

#     def _handle_scenario_a_flow(self, state: ConversationState, extracted_data: dict, intent_data: dict) -> str:
#         """Handle Scenario A: Undefined Product Flow (Section 5)"""
        
#         # Check if we should start with bridge phrase
#         if state.message_count == 1 and not any(extracted_data.values()):
#             # Human-like variations instead of always same phrase
#             greetings = [
#                 "Olá! Que bom falar com você! 😊 Para encontrarmos o imóvel perfeito, me conta: tem algum bairro ou região que te interessa mais?",
#                 "Oi! Tudo bem? 🏡 Para te ajudar melhor, qual região de São Paulo você tem em mente?",
#                 "Olá! Sou a Gaby da Nexon. Que bom você estar aqui! Para começarmos, me diz: tem alguma área preferida na cidade?",
#                 "Oi! 😊 Estou aqui para te ajudar a encontrar o lar perfeito! Para personalizar as opções, qual bairro você imagina?"
#             ]
            
#             # Use different greeting based on time of day
#             hour = datetime.now().hour
#             if 6 <= hour < 12:
#                 time_greeting = "Bom dia! "
#             elif 12 <= hour < 18:
#                 time_greeting = "Boa tarde! "
#             else:
#                 time_greeting = "Boa noite! "
            
#             import random
#             greeting = time_greeting + random.choice(greetings[1:])
#             return greeting
        
#         # Human-like acknowledgment of extracted data
#         acknowledgment = self._acknowledge_extracted_data_humanlike(extracted_data, state)
        
#         # Check if qualified
#         if self._check_qualification_criteria(state, WorkflowType.SCENARIO_A):
#             # Human-like qualification messages
#             qual_messages = [
#                 "Perfeito! 🎯 Já tenho todas as informações essenciais. Vou acionar agora um corretor especialista para continuar com você aqui pelo WhatsApp!",
#                 "Excelente! ✨ Com essas informações, já posso conectar você com o corretor ideal. Ele entra em contato em instantes!",
#                 "Maravilha! 🏡 Agora tenho um perfil completo. Vou acionar nosso especialista para dar continuidade pelo WhatsApp!",
#                 "Ótimo! 😊 Com esses detalhes, já consigo te conectar com o corretor perfeito. Ele vai falar com você em breve!"
#             ]
#             import random
#             return random.choice(qual_messages)
        
#         # Human-like next question
#         next_question = self._get_next_question_humanlike(state)
        
#         return f"{acknowledgment}\n\n{next_question}"
    
#     def _acknowledge_extracted_data_humanlike(self, extracted_data: dict, state: ConversationState) -> str:
#         """Human-like acknowledgment of extracted data"""
        
#         if not any(extracted_data.values()):
#             # No data extracted - use encouraging phrases
#             encouragements = [
#                 "Certo! ",
#                 "Entendi! ",
#                 "Beleza! ",
#                 "Perfeito! ",
#                 "Show! "
#             ]
#             import random
#             return random.choice(encouragements)
        
#         acknowledgments = []
        
#         if extracted_data.get("neighborhoods"):
#             areas = ", ".join(extracted_data["neighborhoods"])
#             neighborhood_phrases = [
#                 f"Adoro {areas}! ",
#                 f"{areas} é uma ótima região! ",
#                 f"Ótima escolha com {areas}! ",
#                 f"{areas} tem ótimas opções! "  # FIXED
#             ]
#             import random
#             acknowledgments.append(random.choice(neighborhood_phrases))
        
#         if extracted_data.get("bedrooms"):
#             count = extracted_data["bedrooms"]
#             word = "dormitório" if count == 1 else "dormitórios"
#             bedroom_phrases = [
#                 f"{count} {word} é uma ótima configuração! ",
#                 f"Perfeito para {count} {word}! ",
#                 f"{count} {word} vai atender bem! "
#             ]
#             import random
#             acknowledgments.append(random.choice(bedroom_phrases))
        
#         if extracted_data.get("budget_min"):
#             budget_text = f"R$ {extracted_data['budget_min']:,.0f}".replace(",", ".")
#             budget_phrases = [
#                 f"Com orçamento de {budget_text}, temos boas opções! ",
#                 f"{budget_text} é uma faixa interessante! ",
#                 f"Dentro de {budget_text} temos várias possibilidades! "
#             ]
#             import random
#             acknowledgments.append(random.choice(budget_phrases))
        
#         if extracted_data.get("property_type"):
#             prop_type = extracted_data["property_type"]
#             type_phrases = [
#                 f"{prop_type.capitalize()} é uma excelente opção! ",
#                 f"Boa escolha com {prop_type}! ",
#                 f"{prop_type.capitalize()} vai atender muito bem! "
#             ]
#             import random
#             acknowledgments.append(random.choice(type_phrases))
        
#         if acknowledgments:
#             return "".join(acknowledgments)
#         else:
#             return "Entendi! "
    
#     def _get_next_question_humanlike(self, state: ConversationState) -> str:
#         """Human-like next question"""
        
#         if not state.neighborhoods:
#             questions = [
#                 "E me conta, tem algum bairro ou região que você prefere?",
#                 "Qual área da cidade te atrai mais?",
#                 "Tem alguma região em mente que gostaria de morar?",
#                 "Sobre localização: qual bairro você imagina?"
#             ]
        
#         elif not state.property_type or state.bedrooms is None:
#             questions = [
#                 "Legal! E sobre o tipo de imóvel: você busca casa ou apartamento? E quantos dormitórios imagina?",
#                 "Beleza! Me diz: prefere casa ou apartamento? E quantos quartos você precisa?",
#                 "Ótimo! Agora sobre o imóvel em si: é casa ou apartamento? E quantos dormitórios?",
#                 "Perfeito! E o imóvel: seria casa ou apartamento? Quantos quartos você tem em mente?"
#             ]
        
#         elif state.minimum_footage is None:
#             questions = [
#                 "Tem alguma metragem mínima que você considera importante?",
#                 "Sobre o tamanho: tem uma metragem mínima em mente?",
#                 "Alguma preferência quanto ao tamanho do imóvel?",
#                 "Tem uma metragem específica que você busca?"
#             ]
        
#         elif not state.purchase_goal:
#             questions = [
#                 "Esse imóvel seria mais para moradia ou para investimento?",
#                 "Vai ser para morar ou como investimento?",
#                 "Será para uso próprio ou como aplicação financeira?",
#                 "O objetivo é moradia ou renda?"
#             ]
        
#         elif state.budget_min is None:
#             questions = [
#                 "Para eu buscar opções reais, qual faixa de investimento você considera? Pode ser aproximada!",
#                 "Qual orçamento você tem em mente? Pode ser uma faixa!",
#                 "Me conta: qual valor você imagina investir? Pode ser uma estimativa!",
#                 "Para encontrarmos algo dentro da realidade, qual seu orçamento aproximado?"
#             ]
        
#         else:
#             questions = [
#                 "Há mais algum detalhe importante que gostaria de compartilhar?",
#                 "Tem alguma preferência específica que ainda não mencionamos?",
#                 "Mais alguma coisa que seja importante para você?",
#                 "Algum outro detalhe que queira acrescentar?"
#             ]
        
#         import random
#         return random.choice(questions)
    
#     def _handle_scenario_b_flow(self, state: ConversationState, extracted_data: dict, crm_data: dict) -> str:
#         """Handle Scenario B: Defined Product Flow (Section 6)"""
        
#         # Opening message (Section 6.1)
#         if state.message_count == 1:
#             product_name = crm_data.get("produto_de_interesse", "este projeto")
#             return f"Oi! Sou a Gaby, da Nexon. Que bom falar com você! Posso te ajudar com informações do {product_name} e responder suas dúvidas."
        
#         # Check for missing profile completion (Section 6.2)
#         if not state.bedrooms:
#             return "Para ser bem precisa nas informações, quantos dormitórios você busca nesse projeto?"
#         elif not state.purchase_goal:
#             return "Esse imóvel seria para moradia ou investimento?"
#         elif not state.budget_min:
#             return "Qual faixa de investimento você tem em mente?"
        
#         # Handle Q&A cycle (Section 6.3)
#         # If user asks a question, answer it
#         if extracted_data.get("is_question", False):
#             return self._answer_question_based_on_kb(state.product_interest)
        
#         # Check if ready for handoff (Section 6.4)
#         if self._check_qualification_criteria(state, WorkflowType.SCENARIO_B):
#             return "Ótimo! Vou acionar agora o corretor especialista desse empreendimento. Ele continua o atendimento com você por aqui."
        
#         return "Tem mais alguma dúvida sobre o projeto que eu possa esclarecer?"

#     def _handle_visit_request(self, state: ConversationState, extracted_data: dict) -> str:
#         """Handle Visit Request (Section 7.1)"""
        
#         if not extracted_data.get("availability"):
#             return "Claro! Quais dias e horários funcionam melhor para você?"
#         else:
#             availability_text = ", ".join(extracted_data["availability"])
#             return f"Perfeito! Vou acionar o corretor especialista para confirmar a visita com você por aqui. Anotei sua disponibilidade: {availability_text}."

#     def _handle_human_request(self) -> str:
#         """Handle Human Request (Section 7.2)"""
#         return "Claro! Vou acionar um corretor especialista para falar com você aqui pelo WhatsApp."

#     def _handle_discard(self, extracted_data: dict) -> str:
#         """Handle Discard (Section 7.3)"""
#         reason = extracted_data.get("discard_reason", "not_specified")
        
#         # Map reason to Portuguese message
#         reason_messages = {
#             "already_bought": "já comprou",
#             "no_financial_conditions": "sem condições financeiras",
#             "not_interested": "não está interessado",
#             "just_browsing": "só está pesquisando/curioso",
#             "gave_up": "desistiu",
#             "missing_documentation": "documentação incompleta",
#             "supplier_broker": "é fornecedor/corretor",
#             "no_response": "não respondeu"
#         }
        
#         reason_text = reason_messages.get(reason, reason)
#         return f"Entendido. Vou registrar que {reason_text}."

#     def _handle_objections(self, user_message: str, state: ConversationState) -> str:
#         """Handle objections (Section 5.6)"""
#         message_lower = user_message.lower()
        
#         if any(phrase in message_lower for phrase in ["só pesquisando", "apenas pesquisando", "só olhando"]):
#             return "Claro! Mesmo pesquisando, entender seu perfil me ajuda a selecionar opções úteis para você."
        
#         elif any(phrase in message_lower for phrase in ["não quero informar orçamento", "sem orçamento", "não digo orçamento"]):
#             return "Sem problema — pode ser só uma faixa aproximada, só para eu não te enviar algo fora da realidade."
        
#         return None

#     def _get_next_question_scenario_a(self, state: ConversationState) -> str:
#         """Get next question for Scenario A (Section 5.4 optimal order)"""
        
#         if not state.neighborhoods:
#             return "você tem algum bairro ou região preferida?"
#         elif not state.property_type or state.bedrooms is None:
#             return "Legal! E sobre o tipo: você busca casa ou apartamento? E quantos dormitórios imagina?"
#         elif state.minimum_footage is None:
#             return "Perfeito! Alguma metragem mínima que te agrade?"
#         elif not state.purchase_goal:
#             return "Esse imóvel seria mais para moradia ou investimento?"
#         elif state.budget_min is None:
#             return "Para eu te sugerir opções reais, qual faixa de investimento está considerando? Pode ser aproximado."
#         else:
#             return "Há mais algum detalhe importante que gostaria de compartilhar?"

#     def _acknowledge_extracted_data(self, extracted_data: dict) -> str:
#         """Acknowledge extracted data in a friendly way"""
#         acknowledgments = []
        
#         if extracted_data.get("neighborhoods"):
#             areas = ", ".join(extracted_data["neighborhoods"])
#             acknowledgments.append(f"região {areas}")
        
#         if extracted_data.get("bedrooms"):
#             count = extracted_data["bedrooms"]
#             word = "dormitório" if count == 1 else "dormitórios"
#             acknowledgments.append(f"{count} {word}")
        
#         if extracted_data.get("budget_min"):
#             budget_text = f"R$ {extracted_data['budget_min']:,.0f}".replace(",", ".")
#             acknowledgments.append(f"orçamento de {budget_text}")
        
#         if extracted_data.get("property_type"):
#             acknowledgments.append(f"{extracted_data['property_type']}")
        
#         if extracted_data.get("purchase_goal"):
#             goal_map = {"moradia": "para morar", "investimento": "para investir"}
#             goal_text = goal_map.get(extracted_data["purchase_goal"], extracted_data["purchase_goal"])
#             acknowledgments.append(goal_text)
        
#         if acknowledgments:
#             return f"Perfeito! 🎯 Anotei aqui: {', '.join(acknowledgments)}."
#         else:
#             return "Certo!"

#     def _check_follow_up_needed(self, phone_number: str, state: ConversationState) -> Optional[str]:
#         """Check if follow-up is needed (Section 9)"""
        
#         if phone_number not in self.follow_up_attempts:
#             self.follow_up_attempts[phone_number] = {
#                 "count": 0,
#                 "last_message": datetime.now()
#             }
#             return None
        
#         attempts = self.follow_up_attempts[phone_number]
        
#         # Check if 24 hours have passed since last message
#         time_since_last = datetime.now() - attempts["last_message"]
        
#         if time_since_last > timedelta(hours=24):
#             attempts["count"] += 1
#             attempts["last_message"] = datetime.now()
            
#             if attempts["count"] == 1:
#                 return "Oi! Só passando para dizer que estou por aqui se quiser continuar 😊"
#             elif attempts["count"] == 2:
#                 return "Separei algumas informações que podem te ajudar quando quiser retomar!"
#             elif attempts["count"] == 3:
#                 return "Fico à disposição! Se quiser, aciono um especialista a qualquer momento."
#             else:
#                 # After 3 attempts, mark as "Não responde"
#                 return "QUALIFIED_NO_RESPONSE"
        
#         return None

#     def _get_crm_status_mapping(self, workflow: WorkflowType, is_qualified: bool, 
#                                discard_reason: str = None) -> tuple:
#         """Get CRM status mapping according to PDF Section 13.2"""
        
#         if workflow == WorkflowType.VISIT_REQUEST:
#             return "Visita agendada (IA)", self.crm_status_map["Visita agendada (IA)"]
        
#         elif workflow == WorkflowType.DISCARD:
#             return "Perdido (Descartados)", self.crm_status_map["Perdido (Descartados)"]
        
#         elif is_qualified:
#             return "Qualificado", self.crm_status_map["Qualificado"]
        
#         elif discard_reason == "no_response":
#             return "Não responde", self.crm_status_map["Não responde"]
        
#         else:
#             return "Pronto para IA", self.crm_status_map["Pronto para IA"]

#     def _generate_conversation_summary(self, state: ConversationState, extracted_data: dict) -> str:
#         """Generate conversation summary for RESUMO field (Section 11.3)"""
        
#         summary_parts = []
        
#         if state.neighborhoods:
#             summary_parts.append(f"Interesse em {', '.join(state.neighborhoods)}")
        
#         if state.bedrooms:
#             summary_parts.append(f"{state.bedrooms} dormitórios")
        
#         if state.property_type:
#             summary_parts.append(f"{state.property_type}")
        
#         if state.budget_min:
#             budget_text = f"R$ {state.budget_min:,.0f}".replace(",", ".")
#             summary_parts.append(f"orçamento {budget_text}")
        
#         if state.purchase_goal:
#             summary_parts.append(f"para {state.purchase_goal}")
        
#         if state.product_interest:
#             summary_parts.append(f"produto: {state.product_interest}")
        
#         if summary_parts:
#             return "Cliente busca: " + ", ".join(summary_parts) + f" | Última interação: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
#         else:
#             return f"Conversa inicial - dados em coleta | Última interação: {datetime.now().strftime('%d/%m/%Y %H:%M')}"

#     def _handle_post_qualification(self, user_message: str, state: ConversationState) -> LLMResponse:
#         """Handle messages after lead is already qualified (PDF-inspired)"""
        
#         text_lower = user_message.lower()
        
#         # 1. If user asks about broker contact (PDF Section 8.5 inspired)
#         if any(word in text_lower for word in ["quando", "horário", "tempo", "ligar", "contato", "ligação", "call"]):
#             response = "O corretor especialista já foi acionado e deve entrar em contato em instantes! Enquanto isso, fico à disposição para qualquer dúvida. 😊"
        
#         # 2. If user wants to update info (PDF Anti-reset principle - Section 11.3)
#         elif any(word in text_lower for word in ["mudar", "alterar", "trocar", "mudança", "atualizar", "change"]):
#             response = "Claro! Para atualizar suas preferências, vou reconectar você com o fluxo de qualificação. Qual informação gostaria de alterar?"
#             # Reset to qualification flow but keep collected data
#             state.status = CRMStatus.IN_PROGRESS
        
#         # 3. If user asks about process/documentation (PDF Section 8.1-8.4)
#         elif any(word in text_lower for word in ["documento", "processo", "escritura", "itbi", "financiamento"]):
#             response = "Essas são excelentes perguntas! O corretor especialista terá todas as informações detalhadas para te explicar. Ele já foi acionado!"
        
#         # 4. If user sends off-topic (PDF Section 8.1 - return to flow)
#         elif any(word in text_lower for word in ["pizza", "comida", "filme", "música", "time", "futebol"]):
#             response = "Interessante! 😊 Meu foco principal é te conectar com o corretor perfeito para seu imóvel. Ele já foi notificado!"
        
#         # 5. Default - Reassure about handoff (PDF Section 5.7/6.4/7.1/7.2)
#         else:
#             response = "Já acionei o corretor especialista! Ele entrará em contato em breve para continuar com você aqui pelo WhatsApp. 🏡✨"
        
#         return LLMResponse(
#             response_message=response,
#             extracted_data={},
#             workflow=state.workflow,
#             should_handoff=False,
#             crm_status="Qualificado",
#             kommo_status_id=89277547,
#             qualified_data={},
#             conversation_summary=f"Pós-qualificação: {user_message[:50]}..."
#         )

#     def process_message(self, user_message: str, conversation_state: ConversationState) -> LLMResponse:
#         """Main message processing with complete PDF implementation"""
        
#         try:
#             # ========== POST-QUALIFICATION HANDLING ==========
#             # Check if already qualified (PDF: Once qualified, broker takes over)
#             if conversation_state.status == CRMStatus.QUALIFIED:
#                 return self._handle_post_qualification(user_message, conversation_state)
            
#             # Get CRM data
#             crm_data = self._get_mock_crm_data(conversation_state.phone_number)
            
#             # Check if follow-up is needed
#             follow_up_message = self._check_follow_up_needed(conversation_state.phone_number, conversation_state)
#             if follow_up_message == "QUALIFIED_NO_RESPONSE":
#                 # Mark as qualified with no response
#                 return LLMResponse(
#                     response_message="",
#                     extracted_data={"discard_reason": "no_response"},
#                     workflow=WorkflowType.DISCARD,
#                     should_handoff=False,
#                     crm_status="Não responde",
#                     kommo_status_id=self.crm_status_map["Não responde"],
#                     qualified_data={},
#                     conversation_summary="Cliente não respondeu após 3 tentativas de follow-up"
#                 )
#             elif follow_up_message:
#                 return LLMResponse(
#                     response_message=follow_up_message,
#                     extracted_data={},
#                     workflow=conversation_state.workflow,
#                     should_handoff=False,
#                     crm_status="Pronto para IA",
#                     kommo_status_id=self.crm_status_map["Pronto para IA"],
#                     qualified_data={},
#                     conversation_summary=crm_data.get("resumo", "")
#                 )
            
#             # Extract data
#             extracted_data = self._extract_data_comprehensive(user_message, conversation_state)
            
#             # Update conversation state
#             for key, value in extracted_data.items():
#                 if value is not None:
#                     setattr(conversation_state, key, value)
            
#             # Determine workflow
#             workflow = self._get_scenario(crm_data, conversation_state)
            
#             # Handle special cases first
#             if extracted_data.get("discard_reason"):
#                 workflow = WorkflowType.DISCARD
#                 response_text = self._handle_discard(extracted_data)
            
#             elif extracted_data.get("visit_intent"):
#                 workflow = WorkflowType.VISIT_REQUEST
#                 response_text = self._handle_visit_request(conversation_state, extracted_data)
            
#             elif extracted_data.get("human_request"):
#                 workflow = WorkflowType.HUMAN_REQUEST
#                 response_text = self._handle_human_request()
            
#             else:
#                 # Check for objections
#                 objection_response = self._handle_objections(user_message, conversation_state)
#                 if objection_response:
#                     response_text = objection_response
                
#                 elif workflow == WorkflowType.SCENARIO_A:
#                     response_text = self._handle_scenario_a_flow(conversation_state, extracted_data, {})
                
#                 elif workflow == WorkflowType.SCENARIO_B:
#                     response_text = self._handle_scenario_b_flow(conversation_state, extracted_data, crm_data)
                
#                 else:
#                     # Default to Scenario A
#                     response_text = self._handle_scenario_a_flow(conversation_state, extracted_data, {})
            
#             # Update workflow
#             conversation_state.workflow = workflow
            
#             # Check qualification
#             is_qualified = self._check_qualification_criteria(conversation_state, workflow)
            
#             # Get CRM status
#             crm_status, kommo_id = self._get_crm_status_mapping(
#                 workflow, 
#                 is_qualified,
#                 extracted_data.get("discard_reason")
#             )
            
#             # Prepare qualified data
#             qualified_data = {
#                 "neighborhoods": conversation_state.neighborhoods,
#                 "bedrooms": conversation_state.bedrooms,
#                 "budget_min": conversation_state.budget_min,
#                 "budget_max": conversation_state.budget_max,
#                 "property_type": conversation_state.property_type,
#                 "minimum_footage": conversation_state.minimum_footage,
#                 "purchase_goal": conversation_state.purchase_goal,
#                 "product_interest": conversation_state.product_interest,
#                 "workflow": workflow.value,
#                 "message_count": conversation_state.message_count,
#                 "qualification_timestamp": datetime.now().isoformat()
#             }
            
#             # Generate conversation summary
#             conversation_summary = self._generate_conversation_summary(conversation_state, extracted_data)
            
#             return LLMResponse(
#                 response_message=response_text,
#                 extracted_data=extracted_data,
#                 workflow=workflow,
#                 should_handoff=is_qualified,
#                 crm_status=crm_status,
#                 kommo_status_id=kommo_id,
#                 qualified_data=qualified_data,
#                 conversation_summary=conversation_summary
#             )
            
#         except Exception as e:
#             print(f"Error in process_message: {e}")
#             return LLMResponse(
#                 response_message="Olá! Sou a Gaby, assistente da Nexon. Minha função é agilizar seu atendimento e já conectar você ao corretor ideal.",
#                 extracted_data={},
#                 workflow=WorkflowType.SCENARIO_A,
#                 should_handoff=False,
#                 crm_status="Pronto para IA",
#                 kommo_status_id=self.crm_status_map["Pronto para IA"],
#                 qualified_data={},
#                 conversation_summary="Erro no processamento"
#             )

# # Alias for backward compatibility
# LLMService.process_conversational_message = LLMService.process_message


import os
import openai
import json
import re
import random
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from models import LLMResponse, WorkflowType, ConversationState, CRMStatus
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    """
    COMPLETE Nexon Conversational Agent - FULL PDF IMPLEMENTATION
    """

    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # If the OpenAI key is out of quota/unavailable, disable LLM calls and
        # rely on keyword fallback to avoid repeated noisy errors.
        self._llm_available: bool = True
        
        # Initialize all PDF-based configurations
        self._init_neighborhoods()
        self._init_knowledge_base()
        self._init_workflow_configs()
        self._init_crm_mappings()
        
        # Follow-up tracking
        self.follow_up_attempts = {}

    def _is_fatal_llm_error(self, e: Exception) -> bool:
        msg = str(e).lower()
        return (
            ("insufficient_quota" in msg)
            or ("exceeded your current quota" in msg)
            or ("didn't provide an api key" in msg)
            or ("error code: 401" in msg)
        )

    def _init_neighborhoods(self):
        """Initialize São Paulo neighborhoods database"""
        self.neighborhoods_db = {
            "jardins": "Jardins", "itaim": "Itaim Bibi", "moema": "Moema", 
            "pinheiros": "Pinheiros", "vila olímpia": "Vila Olímpia", 
            "vila madalena": "Vila Madalena", "brooklin": "Brooklin", 
            "morumbi": "Morumbi", "perdizes": "Perdizes", 
            "alto de pinheiros": "Alto de Pinheiros", "centro": "Centro",
            "vila mariana": "Vila Mariana", "consolação": "Consolação", 
            "liberdade": "Liberdade", "santo amaro": "Santo Amaro",
            "campo belo": "Campo Belo", "ipiranga": "Ipiranga",
            "lapa": "Lapa", "butantã": "Butantã", "tatuapé": "Tatuapé"
        }

    def _init_knowledge_base(self):
        """Initialize real estate knowledge base from PDF"""
        self.knowledge_base = {
            "financiamento": "At Nexon, we work with all financing lines: SFH, SFI, and private credit. Our specialist broker can analyze your profile and indicate the best option!",
            "documentação": "Basic documentation includes ID, CPF, proof of income and residence. For more precise analysis, our broker can detail according to your specific case.",
            "tempo de compra": "The process usually takes 30 to 60 days, depending on financing and documentation. Each case is unique!",
            "entrada": "The minimum down payment varies according to financing, but is usually between 20% to 30% of the property value.",
            "taxa de juros": "Interest rates vary according to the bank and your profile. Our specialist can simulate the best conditions for you!",
            "reforma": "All our properties are delivered in great condition, but if you need renovations, we can connect you with trusted partners!",
            "mudança": "We have partnerships with moving companies to facilitate your transition to your new home!",
            "condomínio": "Condominium fees vary by property and include different benefits. I can check the options that best suit your profile!",
            "itbi": "ITBI is a municipal tax paid on property purchase, usually around 2% to 5% of the assessed value. Our broker can calculate the exact amount!",
            "escritura": "The deed is the document that formalizes the purchase and is registered at the notary. We accompany the entire process for you!",
            "visita": "We can schedule visits according to your availability! What days and times work best for you?",
            "zona": "We work in all zones of São Paulo: Expanded Center, South Zone, West Zone, East Zone and North Zone.",
            "seguro": "We offer surety bond and residential insurance options through our partners!",
            "garantia": "All our developments have builder warranty and follow technical standards."
        }

    def _init_workflow_configs(self):
        """Initialize workflow configurations from PDF"""
        self.workflow_configs = {
            WorkflowType.SCENARIO_A: {
                "name": "Undefined Product Flow",
                "essential_fields": ["neighborhoods", "bedrooms", "budget_min"],
                "optional_fields": ["property_type", "minimum_footage", "purchase_goal"],
                "questions_order": [
                    "neighborhoods",
                    "property_type_bedrooms",  # Combined question
                    "minimum_footage", 
                    "purchase_goal",
                    "budget"
                ]
            },
            WorkflowType.SCENARIO_B: {
                "name": "Defined Product Flow",
                "essential_fields": ["product_interest"],
                "optional_fields": ["bedrooms", "purchase_goal", "budget_min"],
                "validate_profile": True
            },
            WorkflowType.VISIT_REQUEST: {
                "name": "Visit Request",
                "questions": ["visit_availability"]
            },
            WorkflowType.HUMAN_REQUEST: {
                "name": "Human Request",
                "immediate_handoff": True
            },
            WorkflowType.DISCARD: {
                "name": "Discard",
                "reasons": [
                    "already_bought",
                    "no_financial_conditions", 
                    "not_interested",
                    "just_browsing",
                    "gave_up",
                    "missing_documentation",
                    "supplier_broker",
                    "no_response"
                ]
            }
        }

    def _init_crm_mappings(self):
        """Initialize CRM status mappings from PDF Section 13.2"""
        self.crm_status_map = {
            "Ready for AI": 89277543,
            "Qualified": 89277547,
            "Visit scheduled (AI)": 89277551,
            "No response": 96209107,
            "Lost (Discarded)": 143
        }
        
        self.field_mappings = {
            "responsible_company": "Responsible Company",
            "lead_source": "Lead Source", 
            "product_interest": "Product Interest",
            "neighborhoods_of_interest": "Neighborhood(s) of Interest",
            "number_of_bedrooms": "Number of Bedrooms",
            "minimum_desired_footage": "Minimum Desired Footage",
            "budget": "Budget",
            "purchase_goal": "Purchase Goal",
            "property_preferences": "Property Preferences",
            "property_type": "Property Type"
        }

    def _get_mock_crm_data(self, phone_number: str) -> dict:
        """Enhanced mock CRM data with all PDF fields"""
        return {
            "responsible_company": "Nexon",  # Section 2: Agent Routing
            "lead_source": "CTWA",  # Section 3: Initial Approach Rules
            "product_interest": "",  # Section 4: Script Routing
            "neighborhoods_of_interest": [],
            "number_of_bedrooms": None,
            "minimum_desired_footage": None,
            "budget": None,
            "objetivo_compra": None,
            "preferencias_imovel": None,
            "tipo_imovel": None,
            "resumo": "",  # Section 11.3: RESUMO field
            "last_contact": None,
            "follow_up_count": 0
        }

    def _get_scenario(self, crm_data: dict, state: ConversationState) -> WorkflowType:
        """Determine scenario based on CRM data (Section 4, 12)"""
        if state.workflow in [WorkflowType.VISIT_REQUEST, WorkflowType.HUMAN_REQUEST, WorkflowType.DISCARD]:
            return state.workflow
        
        # Check RESUMO field first (Anti-reset - Section 11.3)
        if crm_data.get("resumo") and len(crm_data["resumo"]) > 0:
            # Has history - continue existing conversation
            if "visita" in crm_data["resumo"].lower():
                return WorkflowType.VISIT_REQUEST
            elif any(word in crm_data["resumo"].lower() for word in ["produto", "empreendimento"]):
                return WorkflowType.SCENARIO_B
        
        # Check product interest (Section 4)
        if crm_data["produto_de_interesse"] and len(crm_data["produto_de_interesse"]) > 0:
            return WorkflowType.SCENARIO_B
        
        return WorkflowType.SCENARIO_A

    def _check_anti_reset(self, crm_data: dict, state: ConversationState) -> bool:
        """Check if we should reset greeting (Section 11.3)"""
        if state.message_count == 1 and crm_data.get("resumo") and len(crm_data["resumo"]) > 50:
            # Has existing conversation history - don't reset
            return False
        return True

    def _get_initial_greeting(self, crm_data: dict, state: ConversationState) -> str:
        """Get initial greeting based on lead source (Section 3)"""
        if not self._check_anti_reset(crm_data, state):
            # Anti-reset: Don't repeat greeting if history exists
            return ""
        
        if crm_data.get("lead_source") == "Forms":
            # HSM template message
            return "Hi! I'm Gaby, Nexon's assistant. My job is to speed up your service and connect you with the ideal broker."
        else:
            # CTWA or other - conversational tone
            return "Hi! I'm Gaby from Nexon! 🏡\nHow can I help you find the perfect property today?"

    def _extract_data_comprehensive(self, user_message: str, state: ConversationState) -> dict:
        """Comprehensive data extraction for all PDF fields"""
        extracted = {}
        text_lower = user_message.lower()
        
        # 1. Extract neighborhoods (Section 13.1)
        neighborhoods = []
        for key, display_name in self.neighborhoods_db.items():
            if key in text_lower:
                neighborhoods.append(display_name)
        
        # Also look for neighborhood mentions with different patterns
        neighborhood_patterns = [
            r'(?:no|na|em)\s+(jardins|itaim|moema|pinheiros|vila\s+\w+|brooklin|morumbi)',
            r'(?:bairro|regi[ãa]o|zona)\s+(?:do|da|de)?\s*(\w+\s*\w*)'
        ]
        
        for pattern in neighborhood_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                normalized = match.strip().lower()
                if normalized in self.neighborhoods_db:
                    neighborhoods.append(self.neighborhoods_db[normalized])
        
        if neighborhoods:
            extracted["neighborhoods"] = list(set(neighborhoods))  # Remove duplicates
        
        # 2. Extract bedrooms (Section 13.1)
        bedroom_patterns = [
            r'(\d+)\s*(?:quartos?|dormit[óo]rios?|dorms?)',
            r'(?:um|uma|dois|duas|três|tr[êe]s|quatro|cinco|seis)\s+(?:quarto|quartos|dormit[óo]rio|dormit[óo]rios)',
            r'(\d+)\s*(?:su[íi]tes?|banheiros?)'
        ]
        
        for pattern in bedroom_patterns:
            match = re.search(pattern, text_lower)
            if match:
                text = match.group(1) if match.groups() else match.group(0)
                num_map = {
                    "um": 1, "uma": 1, "dois": 2, "duas": 2, 
                    "três": 3, "três": 3, "quatro": 4, "cinco": 5, "seis": 6
                }
                if text.isdigit():
                    extracted["bedrooms"] = int(text)
                    break
                elif text.lower() in num_map:
                    extracted["bedrooms"] = num_map[text.lower()]
                    break
        
        # 3. Extract budget with multiple patterns (Section 13.1)
        budget_found = False
        
        # Pattern 1: R$ 900.000 or R$900.000
        pattern1 = r'r\$\s*(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)'
        match = re.search(pattern1, text_lower)
        if match:
            try:
                value_text = match.group(1).replace('.', '').replace(',', '.')
                value = float(value_text)
                extracted["budget_min"] = int(value)
                extracted["budget_max"] = int(value * 1.1)
                budget_found = True
            except:
                pass
        
        # Pattern 2: 900 mil, 1 milhão, etc.
        if not budget_found:
            pattern2 = r'(\d+(?:[.,]\d+)?)\s*(mil|milh[oõaã]o|milh[oõ]es|k|m)\s*(?:reais)?'
            match = re.search(pattern2, text_lower)
            if match:
                try:
                    value = float(match.group(1).replace(',', '.'))
                    multiplier_text = match.group(2).lower()
                    
                    if 'mil' in multiplier_text or 'k' in multiplier_text:
                        value *= 1000
                    elif 'milh' in multiplier_text or 'm' in multiplier_text:
                        value *= 1000000
                    
                    extracted["budget_min"] = int(value)
                    extracted["budget_max"] = int(value * 1.1)
                    budget_found = True
                except:
                    pass
        
        # Pattern 3: Numbers that look like budgets
        if not budget_found:
            large_numbers = re.findall(r'\b(\d{4,7})\b', text_lower.replace('.', ''))
            if large_numbers:
                try:
                    largest = max([int(num) for num in large_numbers])
                    if 50000 <= largest <= 10000000:  # Reasonable budget range
                        extracted["budget_min"] = largest
                        extracted["budget_max"] = int(largest * 1.1)
                except:
                    pass
        
        # 4. Extract property type (Section 13.1)
        if any(word in text_lower for word in ["apartamento", "apto", "apartment", "apt"]):
            extracted["property_type"] = "apartamento"
        elif any(word in text_lower for word in ["casa", "house", "sobrado", "townhouse", "vivenda"]):
            extracted["property_type"] = "casa"
        elif any(word in text_lower for word in ["studio", "estúdio", "estudio"]):
            extracted["property_type"] = "studio"
        elif any(word in text_lower for word in ["cobertura", "penthouse", "duplex"]):
            extracted["property_type"] = "cobertura"
        elif any(word in text_lower for word in ["kitnet", "kitinete"]):
            extracted["property_type"] = "kitnet"
        
        # 5. Extract minimum footage (Section 13.1)
        footage_patterns = [
            r'(\d+)\s*(?:m²|m2|metros?|m\s*²|m\s*2)',
            r'(\d+)\s*(?:metros?\s+quadrados?|m\s*quadrados?)',
            r'(\d+)\s*(?:m\s*de\s+[áa]rea|área\s+de\s+\d+\s*m)'
        ]
        
        for pattern in footage_patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    extracted["minimum_footage"] = int(match.group(1))
                    break
                except:
                    continue
        
        # 6. Extract purchase goal (Section 13.1)
        if any(word in text_lower for word in ["morar", "moradia", "viver", "residir", "habitar"]):
            extracted["purchase_goal"] = "moradia"
        elif any(word in text_lower for word in ["investimento", "investir", "alugar", "renda", "retorno"]):
            extracted["purchase_goal"] = "investimento"
        elif any(word in text_lower for word in ["veraneio", "férias", "fim de semana"]):
            extracted["purchase_goal"] = "lazer"
        
        # 7. Extract product interest (Section 4)
        product_keywords = ["empreendimento", "projeto", "condomínio", "residencial", "torre"]
        for keyword in product_keywords:
            if keyword in text_lower:
                # Extract the product name
                words = text_lower.split()
                for i, word in enumerate(words):
                    if word == keyword and i + 1 < len(words):
                        extracted["product_interest"] = words[i + 1].capitalize()
                        break
        
        # 8. Extract discard reasons (Section 7.3)
        discard_patterns = {
            "already_bought": [r'já comprei', r'já adquiri', r'já fechei'],
            "no_financial_conditions": [r'sem condi[çc][õo]es', r'não tenho dinheiro', r'sem grana'],
            "not_interested": [r'não estou interessado', r'não quero', r'sem interesse'],
            "just_browsing": [r'só pesquisando', r'só olhando', r'apenas curios'],
            "gave_up": [r'desisti', r'abandonei', r'deixei para lá'],
            "missing_documentation": [r'sem documento', r'sem papelada', r'documentação incompleta'],
            "supplier_broker": [r'sou corretor', r'sou fornecedor', r'trabalho no ramo']
        }
        
        for reason, patterns in discard_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    extracted["discard_reason"] = reason
                    break
        
        return extracted

    def _analyze_intent_with_llm(self, user_message: str, state: ConversationState) -> Dict[str, Any]:
        """Use LLM to analyze user intent with natural language understanding"""
        
        system_prompt = """You are analyzing user messages for a real estate assistant. 
        IMPORTANT: All responses must be in ENGLISH only. Never use Portuguese in any response.
        
        Classify the user's intent into one or more of these categories:
        
        1. GREETING - Simple hello, hi, good morning
        2. PROPERTY_SEARCH - Looking for properties, asking about neighborhoods/bedrooms/budget
        3. VISIT_REQUEST - Wants to schedule a property visit/tour
        4. HUMAN_REQUEST - Wants to speak with human agent/broker
        5. QUESTION - Asking about process, documentation, financing, etc.
        6. OBJECTION - Hesitating, just browsing, budget concerns
        7. UPDATE - Wants to change/update previous information
        8. DISCARD - No longer interested, already bought, etc.
        9. OFF_TOPIC - Unrelated topics (food, weather, sports)
        
        Respond with JSON only: {
            "primary_intent": "string",
            "secondary_intents": ["string"],
            "confidence": 0.0-1.0,
            "needs_extraction": true/false,
            "should_handoff": true/false
        }"""
        
        try:
            if not self._llm_available:
                raise RuntimeError("LLM disabled")

            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            intent_data = json.loads(response.choices[0].message.content)
            return intent_data
            
        except Exception as e:
            if self._is_fatal_llm_error(e):
                self._llm_available = False
                print("Nexon notice: LLM unavailable; using keyword intent fallback.")
            else:
                print(f"LLM intent analysis error: {str(e)[:200]}")
            # Fallback to keyword matching
            text_lower = user_message.lower()
            
            # Improved keyword matching
            visit_keywords = ["visita", "tour", "conhecer", "agendar", "marcar", "ver pessoalmente", "visitar", "conhecer pessoalmente"]
            human_keywords = ["humano", "pessoa", "corretor", "especialista", "falar com", "atendente", "atendimento humano", "falar com alguém"]
            
            if any(keyword in text_lower for keyword in visit_keywords):
                return {
                    "primary_intent": "VISIT_REQUEST",
                    "secondary_intents": [],
                    "confidence": 0.9,
                    "needs_extraction": True,
                    "should_handoff": True
                }
            
            elif any(keyword in text_lower for keyword in human_keywords):
                return {
                    "primary_intent": "HUMAN_REQUEST",
                    "secondary_intents": [],
                    "confidence": 0.9,
                    "needs_extraction": False,
                    "should_handoff": True
                }
            
            # Default to property search
            return {
                "primary_intent": "PROPERTY_SEARCH",
                "secondary_intents": [],
                "confidence": 0.6,
                "needs_extraction": True,
                "should_handoff": False
            }

    def _check_qualification_criteria(self, state: ConversationState, workflow: WorkflowType) -> bool:
        """Check qualification criteria based on workflow (Section 12)"""
        
        if workflow == WorkflowType.SCENARIO_A:
            # Scenario A: 3 essential fields (Section 5.2)
            return (len(state.neighborhoods) > 0 and 
                    state.bedrooms is not None and 
                    state.budget_min is not None)
        
        elif workflow == WorkflowType.SCENARIO_B:
            # Scenario B: Maintained interest after Q&A (Section 6.4)
            # At least 3 messages and product interest is set
            return (state.message_count >= 3 and 
                    state.product_interest is not None)
        
        elif workflow == WorkflowType.VISIT_REQUEST:
            # Visit request qualifies immediately (Section 7.1)
            return True
        
        elif workflow == WorkflowType.HUMAN_REQUEST:
            # Human request qualifies immediately (Section 7.2)
            return True
        
        elif workflow == WorkflowType.DISCARD:
            # Discard doesn't qualify (Section 7.3)
            return False
        
        return False

    def _handle_scenario_a_flow(self, state: ConversationState, extracted_data: dict) -> str:
        """Handle Scenario A: Undefined Product Flow (Section 5)"""
        
        # Check if we should start with bridge phrase
        if state.message_count == 1 and not any(extracted_data.values()):
            # Human-like variations
            hour = datetime.now().hour
            if 6 <= hour < 12:
                time_greeting = "Good morning! "
            elif 12 <= hour < 18:
                time_greeting = "Good afternoon! "
            else:
                time_greeting = "Good evening! "
            
            greetings = [
                f"{time_greeting}Great to talk to you! 😊 To find the perfect property, tell me: is there any neighborhood or area that interests you more?",
                f"{time_greeting}How are you? 🏡 To help you better, what area of São Paulo do you have in mind?",
                f"{time_greeting}I'm Gaby from Nexon. Great to have you here! To get started, tell me: do you have any preferred area in the city?",
                f"{time_greeting}😊 I'm here to help you find the perfect home! To personalize the options, what neighborhood do you imagine?"
            ]
            
            return random.choice(greetings)
        
        # Human-like acknowledgment
        acknowledgment = self._acknowledge_extracted_data_humanlike(extracted_data)
        
        # Check if qualified
        if self._check_qualification_criteria(state, WorkflowType.SCENARIO_A):
            qual_messages = [
                "Perfect! 🎯 I already have all the essential information. I'll activate a specialist broker now to continue with you here via WhatsApp!",
                "Excellent! ✨ With this information, I can now connect you with the ideal broker. He'll contact you in moments!",
                "Wonderful! 🏡 Now I have a complete profile. I'll activate our specialist to continue via WhatsApp!",
                "Great! 😊 With these details, I can now connect you with the perfect broker. He'll talk to you soon!"
            ]
            return random.choice(qual_messages)
        
        # Human-like next question
        next_question = self._get_next_question_humanlike(state)
        
        return f"{acknowledgment}\n\n{next_question}"

    def _acknowledge_extracted_data_humanlike(self, extracted_data: dict) -> str:
        """Human-like acknowledgment of extracted data"""
        
        if not any(extracted_data.values()):
            encouragements = [
                "Got it! ",
                "I understand! ",
                "Great! ",
                "Perfect! ",
                "Awesome! "
            ]
            return random.choice(encouragements)
        
        acknowledgments = []
        
        if extracted_data.get("neighborhoods"):
            areas = ", ".join(extracted_data["neighborhoods"])
            neighborhood_phrases = [
                f"I love {areas}! ",
                f"{areas} is a great area! ",
                f"Great choice with {areas}! ",
                f"{areas} has great options! "
            ]
            acknowledgments.append(random.choice(neighborhood_phrases))
        
        if extracted_data.get("bedrooms"):
            count = extracted_data["bedrooms"]
            word = "bedroom" if count == 1 else "bedrooms"
            bedroom_phrases = [
                f"{count} {word} is a great configuration! ",
                f"Perfect for {count} {word}! ",
                f"{count} {word} will work well! "
            ]
            acknowledgments.append(random.choice(bedroom_phrases))
        
        if extracted_data.get("budget_min"):
            budget_text = f"${extracted_data['budget_min']:,.0f}"
            budget_phrases = [
                f"With a budget of {budget_text}, we have good options! ",
                f"{budget_text} is an interesting range! ",
                f"Within {budget_text} we have several possibilities! "
            ]
            acknowledgments.append(random.choice(budget_phrases))
        
        if extracted_data.get("property_type"):
            prop_type = extracted_data["property_type"]
            type_phrases = [
                f"{prop_type.capitalize()} is an excellent option! ",
                f"Great choice with {prop_type}! ",
                f"{prop_type.capitalize()} will work really well! "
            ]
            acknowledgments.append(random.choice(type_phrases))
        
        if acknowledgments:
            return "".join(acknowledgments)
        else:
            return "I understand! "

    def _get_next_question_humanlike(self, state: ConversationState) -> str:
        """Human-like next question"""
        
        if not state.neighborhoods:
            questions = [
                "So tell me, is there any neighborhood or area you prefer?",
                "What part of the city appeals to you most?",
                "Do you have any specific area in mind where you'd like to live?",
                "About location: what neighborhood do you imagine?"
            ]
        
        elif not state.property_type or state.bedrooms is None:
            questions = [
                "Nice! And about the property type: are you looking for a house or apartment? And how many bedrooms?",
                "Great! Tell me: do you prefer a house or apartment? And how many bedrooms do you need?",
                "Perfect! Now about the property itself: is it a house or apartment? And how many bedrooms?",
                "Excellent! And the property: would it be a house or apartment? How many bedrooms do you have in mind?"
            ]
        
        elif state.minimum_footage is None:
            questions = [
                "Is there any minimum footage you consider important?",
                "About size: do you have a minimum footage in mind?",
                "Any preference regarding the property size?",
                "Do you have specific footage you're looking for?"
            ]
        
        elif not state.purchase_goal:
            questions = [
                "Would this property be more for living or investment?",
                "Will it be for you to live in or as an investment?",
                "Is it for personal use or as a financial investment?",
                "Is the goal living accommodation or income?"
            ]
        
        elif state.budget_min is None:
            questions = [
                "So I can search for real options, what investment range are you considering? Can be approximate!",
                "What budget do you have in mind? It can be a range!",
                "Tell me: what value are you imagining to invest? Can be an estimate!",
                "To find something realistic, what's your approximate budget?"
            ]
        
        else:
            questions = [
                "Is there any other important detail you'd like to share?",
                "Do you have any specific preference we haven't mentioned?",
                "Anything else that's important to you?",
                "Any other detail you'd like to add?"
            ]
        
        return random.choice(questions)

    def _handle_scenario_b_flow(self, state: ConversationState, extracted_data: dict, crm_data: dict) -> str:
        """Handle Scenario B: Defined Product Flow (Section 6)"""
        
        # Opening message (Section 6.1)
        if state.message_count == 1:
            product_name = crm_data.get("product_interest", "this project")
            return f"Hi! I'm Gaby from Nexon. Great to talk to you! Can I help you with information about {product_name} and answer your questions?"
        
        # Check for missing profile completion (Section 6.2)
        if not state.bedrooms:
            return "To be precise with the information, how many bedrooms are you looking for in this project?"
        elif not state.purchase_goal:
            return "Would this property be for living or investment?"
        elif not state.budget_min:
            return "What investment range do you have in mind?"
        
        # Handle Q&A cycle (Section 6.3)
        # If user asks a question, answer it
        if extracted_data.get("is_question", False):
            return self._answer_question_based_on_kb(state.product_interest)
        
        # Check if ready for handoff (Section 6.4)
        if self._check_qualification_criteria(state, WorkflowType.SCENARIO_B):
            return "Great! I'll activate the specialist broker for this project now. He'll continue your service here."
        
        return "Do you have any other questions about the project I can clarify?"

    def _handle_visit_request(self, state: ConversationState, extracted_data: dict) -> str:
        """Handle Visit Request (Section 7.1)"""
        
        if not extracted_data.get("availability"):
            return "Perfect! What days and times work best for you?"
        else:
            availability_text = ", ".join(extracted_data["availability"])
            return f"Excellent! I'll activate the specialist broker to confirm the visit with you here. I noted your availability: {availability_text}."

    def _handle_human_request(self) -> str:
        """Handle Human Request (Section 7.2)"""
        return "Perfect! I'll activate a specialist broker to talk with you here via WhatsApp."

    def _handle_discard(self, extracted_data: dict) -> str:
        """Handle Discard (Section 7.3)"""
        reason = extracted_data.get("discard_reason", "not_specified")
        
        # Map reason to English message
        reason_messages = {
            "already_bought": "already bought",
            "no_financial_conditions": "no financial conditions",
            "not_interested": "not interested",
            "just_browsing": "just browsing/curious",
            "gave_up": "gave up",
            "missing_documentation": "incomplete documentation",
            "supplier_broker": "is supplier/broker",
            "no_response": "did not respond"
        }
        
        reason_text = reason_messages.get(reason, reason)
        return f"Understood. I'll record that {reason_text}."

    def _handle_objections(self, user_message: str, state: ConversationState) -> str:
        """Handle objections (Section 5.6)"""
        message_lower = user_message.lower()
        
        if any(phrase in message_lower for phrase in ["just researching", "only looking", "just browsing"]):
            return "Perfect! Even while researching, understanding your profile helps me select useful options for you."
        
        elif any(phrase in message_lower for phrase in ["don't want to inform budget", "no budget", "won't say budget"]):
            return "No problem — it can just be an approximate range, just so I don't send you something unrealistic."
        
        return None

    def _check_follow_up_needed(self, phone_number: str, state: ConversationState) -> Optional[str]:
        """Check if follow-up is needed (Section 9)"""
        
        if phone_number not in self.follow_up_attempts:
            self.follow_up_attempts[phone_number] = {
                "count": 0,
                "last_message": datetime.now()
            }
            return None
        
        attempts = self.follow_up_attempts[phone_number]
        
        # Check if 24 hours have passed since last message
        time_since_last = datetime.now() - attempts["last_message"]
        
        if time_since_last > timedelta(hours=24):
            attempts["count"] += 1
            attempts["last_message"] = datetime.now()
            
            if attempts["count"] == 1:
                return "Hi! Just checking in to let you know I'm here if you want to continue 😊"
            elif attempts["count"] == 2:
                return "I've saved some information that might help when you're ready to resume!"
            elif attempts["count"] == 3:
                return "I'm here to help! If you'd like, I can activate a specialist anytime."
            else:
                # After 3 attempts, mark as "No response"
                return "QUALIFIED_NO_RESPONSE"
        
        return None

    def _get_crm_status_mapping(self, workflow: WorkflowType, is_qualified: bool, 
                               discard_reason: str = None) -> tuple:
        """Get CRM status mapping according to PDF Section 13.2"""
        
        if workflow == WorkflowType.VISIT_REQUEST:
            return "Visit scheduled (AI)", self.crm_status_map["Visit scheduled (AI)"]
        
        elif workflow == WorkflowType.DISCARD:
            return "Lost (Discarded)", self.crm_status_map["Lost (Discarded)"]
        
        elif is_qualified:
            return "Qualified", self.crm_status_map["Qualified"]
        
        elif discard_reason == "no_response":
            return "No response", self.crm_status_map["No response"]
        
        else:
            return "Ready for AI", self.crm_status_map["Ready for AI"]

    def _generate_conversation_summary(self, state: ConversationState, extracted_data: dict) -> str:
        """Generate conversation summary for RESUMO field (Section 11.3)"""
        
        summary_parts = []
        
        if state.neighborhoods:
            summary_parts.append(f"Interest in {', '.join(state.neighborhoods)}")
        
        if state.bedrooms:
            summary_parts.append(f"{state.bedrooms} bedrooms")
        
        if state.property_type:
            summary_parts.append(f"{state.property_type}")
        
        if state.budget_min:
            budget_text = f"${state.budget_min:,.0f}"
            summary_parts.append(f"budget {budget_text}")
        
        if state.purchase_goal:
            summary_parts.append(f"for {state.purchase_goal}")
        
        if state.product_interest:
            summary_parts.append(f"product: {state.product_interest}")
        
        if summary_parts:
            return "Client looking for: " + ", ".join(summary_parts) + f" | Last interaction: {datetime.now().strftime('%m/%d/%Y %H:%M')}"
        else:
            return f"Initial conversation - data collection in progress | Last interaction: {datetime.now().strftime('%m/%d/%Y %H:%M')}"

    def _handle_post_qualification(self, user_message: str, state: ConversationState) -> LLMResponse:
        """Handle messages after lead is already qualified (PDF-inspired)"""
        
        text_lower = user_message.lower()
        
        # 1. If user asks about broker contact (PDF Section 8.5 inspired)
        if any(word in text_lower for word in ["when", "time", "schedule", "call", "contact", "calling"]):
            response = "The specialist broker has already been activated and should contact you shortly! Meanwhile, I'm here for any questions. 😊"
        
        # 2. If user wants to update info (PDF Anti-reset principle - Section 11.3)
        elif any(word in text_lower for word in ["change", "update", "modify", "alter", "switch"]):
            response = "Of course! To update your preferences, I'll reconnect you with the qualification flow. What information would you like to change?"
            # Reset to qualification flow but keep collected data
            state.status = CRMStatus.IN_PROGRESS
        
        # 3. If user asks about process/documentation (PDF Section 8.1-8.4)
        elif any(word in text_lower for word in ["document", "process", "deed", "itbi", "financing", "loan"]):
            response = "These are excellent questions! The specialist broker will have all the detailed information to explain to you. He has already been activated!"
        
        # 4. If user sends off-topic (PDF Section 8.1 - return to flow)
        elif any(word in text_lower for word in ["pizza", "food", "movie", "music", "team", "soccer", "football"]):
            response = "Interesting! 😊 My main focus is connecting you with the perfect broker for your property. He has already been notified!"
        
        # 5. Default - Reassure about handoff (PDF Section 5.7/6.4/7.1/7.2)
        else:
            response = "I've already activated a specialist broker! He will contact you soon to continue with you here via WhatsApp. 🏡✨"
        
        return LLMResponse(
            response_message=response,
            extracted_data={},
            workflow=state.workflow,
            should_handoff=False,
            crm_status="Qualified",
            kommo_status_id=89277547,
            qualified_data={},
            conversation_summary=f"Post-qualification: {user_message[:50]}..."
        )

    def process_message(self, user_message: str, conversation_state: ConversationState) -> LLMResponse:
        """Main message processing with complete PDF implementation"""
        
        try:
            # ========== POST-QUALIFICATION HANDLING ==========
            if conversation_state.status == CRMStatus.QUALIFIED:
                return self._handle_post_qualification(user_message, conversation_state)
            
            # ========== LLM INTENT DETECTION ==========
            intent_data = self._analyze_intent_with_llm(user_message, conversation_state)
            print(f"🔍 DEBUG INTENT: {intent_data}")  # Debug line
            
            # Handle special intents immediately
            if intent_data["primary_intent"] == "VISIT_REQUEST":
                return LLMResponse(
                    response_message="Perfect! What days and times work best for you?",
                    extracted_data={"visit_intent": True},
                    workflow=WorkflowType.VISIT_REQUEST,
                    should_handoff=True,
                    crm_status="Visit scheduled (AI)",
                    kommo_status_id=89277551,
                    qualified_data={"intent": "visit_request"},
                    conversation_summary="Client requested visit scheduling"
                )
            
            elif intent_data["primary_intent"] == "HUMAN_REQUEST":
                return LLMResponse(
                    response_message="Perfect! I'll activate a specialist broker to talk with you here via WhatsApp.",
                    extracted_data={"human_request": True},
                    workflow=WorkflowType.HUMAN_REQUEST,
                    should_handoff=True,
                    crm_status="Qualified",
                    kommo_status_id=89277547,
                    qualified_data={"intent": "human_request"},
                    conversation_summary="Client requested human agent assistance"
                )
            
            elif intent_data["primary_intent"] == "DISCARD":
                return LLMResponse(
                    response_message="Understood. I'll record this here.",
                    extracted_data={"discard_reason": "user_requested"},
                    workflow=WorkflowType.DISCARD,
                    should_handoff=False,
                    crm_status="Lost (Discarded)",
                    kommo_status_id=143,
                    qualified_data={"intent": "discard"},
                    conversation_summary="Client requested to be discarded"
                )
                        
            # Get CRM data
            crm_data = self._get_mock_crm_data(conversation_state.phone_number)
            
            # Check if follow-up is needed
            follow_up_message = self._check_follow_up_needed(conversation_state.phone_number, conversation_state)
            if follow_up_message == "QUALIFIED_NO_RESPONSE":
                # Mark as qualified with no response
                return LLMResponse(
                    response_message="",
                    extracted_data={"discard_reason": "no_response"},
                    workflow=WorkflowType.DISCARD,
                    should_handoff=False,
                    crm_status="No response",
                    kommo_status_id=self.crm_status_map["No response"],
                    qualified_data={},
                    conversation_summary="Client did not respond after 3 follow-up attempts"
                )
            elif follow_up_message:
                return LLMResponse(
                    response_message=follow_up_message,
                    extracted_data={},
                    workflow=conversation_state.workflow,
                    should_handoff=False,
                    crm_status="Ready for AI",
                    kommo_status_id=self.crm_status_map["Ready for AI"],
                    qualified_data={},
                    conversation_summary=crm_data.get("summary", "")
                )
            
            # Extract data
            extracted_data = self._extract_data_comprehensive(user_message, conversation_state)
            
            # Update conversation state
            for key, value in extracted_data.items():
                if value is not None:
                    setattr(conversation_state, key, value)
            
            # Determine workflow
            workflow = self._get_scenario(crm_data, conversation_state)
            
            # Handle Scenario A flow
            response_text = self._handle_scenario_a_flow(conversation_state, extracted_data)
            
            # Update workflow
            conversation_state.workflow = workflow
            
            # Check qualification
            is_qualified = self._check_qualification_criteria(conversation_state, workflow)
            
            # Get CRM status
            crm_status, kommo_id = self._get_crm_status_mapping(
                workflow, 
                is_qualified,
                extracted_data.get("discard_reason")
            )
            
            # Prepare qualified data
            qualified_data = {
                "neighborhoods": conversation_state.neighborhoods,
                "bedrooms": conversation_state.bedrooms,
                "budget_min": conversation_state.budget_min,
                "budget_max": conversation_state.budget_max,
                "property_type": conversation_state.property_type,
                "minimum_footage": conversation_state.minimum_footage,
                "purchase_goal": conversation_state.purchase_goal,
                "product_interest": conversation_state.product_interest,
                "workflow": workflow.value,
                "message_count": conversation_state.message_count,
                "qualification_timestamp": datetime.now().isoformat()
            }
            
            # Generate conversation summary
            conversation_summary = self._generate_conversation_summary(conversation_state, extracted_data)
            
            return LLMResponse(
                response_message=response_text,
                extracted_data=extracted_data,
                workflow=workflow,
                should_handoff=is_qualified,
                crm_status=crm_status,
                kommo_status_id=kommo_id,
                qualified_data=qualified_data,
                conversation_summary=conversation_summary
            )
            
        except Exception as e:
            print(f"Error in process_message: {e}")
            return LLMResponse(
                response_message="Hi! I'm Gaby, Nexon's assistant. My job is to speed up your service and connect you with the ideal broker.",
                extracted_data={},
                workflow=WorkflowType.SCENARIO_A,
                should_handoff=False,
                crm_status="Ready for AI",
                kommo_status_id=self.crm_status_map["Ready for AI"],
                qualified_data={},
                conversation_summary="Error in processing"
            )

# Alias for backward compatibility
LLMService.process_conversational_message = LLMService.process_message