




import re
import json
import requests
import os
from typing import Dict, Any, Optional, Tuple, List
from datetime import datetime, timedelta
import random
import openai


class PropertyConsultantBot:
    """
    Property consultant bot for Brazilian real estate.
    
    ✨ ENHANCED VERSION with:
    1. Better irrelevant input detection and handling
    2. Robust data extraction from confusing/misleading inputs  
    3. Improved property display flow with user preferences
    
    Data-driven state machine: LLM for understanding, code for control.
    """
    
    def __init__(self, openai_client, model: str = "gpt-4o-mini"):
        self.client = openai_client
        self.model = model
        self.sessions: Dict[str, Dict] = {}
        
        # Brazilian Real Estate Expert Persona (English-speaking)
        self.personality = {
            'name': 'Aira',
            'title': 'Senior Real Estate Consultant',
            'experience': 'over 20 years',
            'style': 'professional, experienced, attentive',
            'emoji': '🤵',
            'responses': {
                'greeting': [
                    f"Hello! I'm Aira, your virtual real estate consultant specializing in the Brazilian market. {{emoji}}",
                    f"Welcome! I'm Aira, a property specialist working in São Paulo, Rio, and other major cities. {{emoji}}",
                    f"Nice to meet you! Aira here, a real estate consultant helping clients find ideal properties in Brazil. {{emoji}}"
                ],
                'casual_response': [
                    "Interesting topic! 😊 But let's get back to what I can really help you with...",
                    "I like that subject! 🎯 But my real expertise is in properties. So...",
                    "Enjoyable conversation! 😄 Let's focus on what matters for you..."
                ],
                'redirect': [
                    "Speaking of important things... {question}",
                    "Getting back to our main focus... {question}",
                    "What will really make a difference for you is... {question}"
                ],
                'professional_acknowledgment': [
                    "Excellent, I understand perfectly.",
                    "Perfect, that gives me a clear direction.",
                    "Very good, this information is crucial."
                ],
                'budget_flexibility': [
                    "That's quite close to the typical range. Let me work with that.",
                    "It's a bit below average, but I can find good options within that range.",
                    "The budget is slightly lower than usual, but there might be some excellent opportunities."
                ]
            }
        }
        
        # Data-Driven State Machine Configuration
        self.REQUIRED_FIELDS = ["property_type", "area", "bedroom", "budget", "purpose"]
        self.FIELD_ORDER = ["property_type", "area", "bedroom", "budget", "purpose"]  # Conversation flow order
        
        # Canonical property type values (used for normalisation)
        self.PROPERTY_TYPES = [
            "Apartamento", "Casa", "Studio", "Cobertura",
            "Casa em condomínio", "Residencial", "Comercial", "Villa"
        ]

        # Field-specific configurations (questions + suggestions when user is unsure)
        self.field_configs = {
            "property_type": {
                "question_templates": [
                    f"Hi there! I'm Aira, your real estate consultant. {{emoji}} What type of property are you looking for?\n\n• **Apartamento** (apartment)\n• **Casa** (house)\n• **Studio** (studio flat)\n• **Cobertura** (penthouse)\n• **Casa em condomínio** (gated-community house)\n• **Villa** (villa)\n• **Residencial** (residential complex)\n• **Comercial** (commercial)\n\nYou can pick one or several — just list them!",
                    f"Welcome! {{emoji}} Let's start by narrowing down the property type that suits you best:\n\n• **Apartamento** · **Casa** · **Studio** · **Cobertura** · **Villa** · **Casa em condomínio** · **Residencial** · **Comercial**\n\nFeel free to mention one or more options.",
                    f"Great to have you here! {{emoji}} To kick things off — which type(s) of property interest you?\n\n*(Apartamento, Casa, Studio, Cobertura, Villa, Casa em condomínio, Residencial, Comercial)*\n\nYou can name as many as you like."
                ],
                "suggestion_templates": [
                    f"No problem, {{emoji}} here's a quick guide:\n\n• **Apartamento** — apartment in a building; most popular in cities\n• **Casa** — standalone house\n• **Studio** — compact open-plan unit, great for singles\n• **Cobertura** — penthouse/rooftop apartment\n• **Villa** — villa, often in resort or gated areas\n• **Casa em condomínio** — house inside a gated community\n• **Residencial** — residential complex / condominium\n• **Comercial** — commercial space\n\nWhich sounds closest to what you have in mind?",
                    f"Here are the most common choices. {{emoji}}\n\n• Big-city living → **Apartamento** or **Studio**\n• More space & privacy → **Casa** or **Villa**\n• Luxury / high floor → **Cobertura**\n• Gated security → **Casa em condomínio**\n\nWhich fits your lifestyle?"
                ],
                "extraction_keywords": ["apartment", "house", "studio", "penthouse", "villa", "cobertura", "casa", "apartamento", "comercial", "residencial"],
                "validation_func": self._validate_property_type
            },
            "area": {
                "question_templates": [
                    f"Perfect. {{emoji}} Which city or neighbourhood in Brazil are you considering?",
                    f"Got it! {{emoji}} Which city or neighbourhood in Brazil would you like to search in?",
                    f"Great choice. {{emoji}} Which Brazilian city or area are you considering?"
                ],
                "suggestion_templates": [
                    f"Happy to help. {{emoji}}\n\n**Cities that work well for most clients:**\n• **São Paulo** — Pinheiros, Moema, Jardins, Vila Olímpia\n• **Rio de Janeiro** — Leblon, Ipanema, Barra da Tijuca\n• **Brasília** — Asa Sul, Águas Claras\n\nPick one of these or name another area you have in mind.",
                    f"No rush. {{emoji}}\n\nMost clients begin with a city and then refine to a neighborhood. A practical way to start is by city, then neighborhood:\n• **São Paulo** — Jardins, Pinheiros, Moema\n• **Rio de Janeiro** — Leblon, Ipanema, Barra\n\nWhich of these feels closer to what you’re looking for, or is there another city you prefer?",
                    f"Sure. {{emoji}}\n\n**Quick orientation:**\n- Prefer a **big city**? — São Paulo or Rio (we can narrow to a neighborhood next).\n• Already have a **neighborhood** in mind? — e.g. Jardins, Pinheiros, Leblon.\n\nYou can answer with a city or neighborhood, and we’ll refine from there."
                ],
                "extraction_keywords": ["area", "location", "city", "neighborhood"],
                "validation_func": self._validate_area
            },
            "bedroom": {
                "question_templates": [
                    f"Perfect. {{emoji}} How many bedrooms would ideally suit your needs?",
                    f"Excellent. {{emoji}} How many bedrooms would ideally suit your needs?",
                    f"Understood. {{emoji}} What's your preferred number of bedrooms?"
                ],
                "suggestion_templates": [
                    f"Here’s a simple guide, {{emoji}}\n\n• **1–2 bedrooms** — works well for one person or a couple, with the option of a small office or guest space\n• **2–3 bedrooms** — more comfortable when you want extra space, guests, or a dedicated workspace\n\nWho will be living there, and what number or range feels right?",
                    f"Think of how much space you actually want. {{emoji}}\n• i think range will be → **1–2**\n• More people or more comfort → **2–3** \n\nYou can give a number or a range. What fits you best?",
                    f"No problem. {{emoji}}\n\n**Practical ranges:**\n• **1–2 bedrooms** — very common; flexible for one person or a couple.\n• **2–3 bedrooms** — good if you want more comfort, an office, or space for guests.\n• Say a number or range and we’ll lock it in."
                ],
                "suggestion_templates_with_hint": {
                    "family": [
                        f"For a family, {{emoji}} **3–4 bedrooms** tends to work best — room for everyone plus flexibility. Does that sound right for you?",
                        f"Given it’s for a family, I’d lean toward **3 or 4 bedrooms**. {{emoji}} We can refine once we see options. Good for you?",
                        f"**3–4 bedrooms** is usually the sweet spot for families. {{emoji}} Want to go with that so we can focus the search?",
                    ],
                    "friends": [
                        f"For sharing with friends, {{emoji}} **2–3 bedrooms** is usually the right balance. Sound good?",
                        f"I’d suggest **2–3 bedrooms** for roommates — enough space without overdoing it. {{emoji}} Works for you?",
                    ],
                    "couple": [
                        f"For you two, {{emoji}} **1–2 bedrooms** is typically enough — bedroom plus space to work or relax. Does that work?",
                        f"I’d suggest **1–2 bedrooms** for a couple. {{emoji}} We can always look at 3 if you want a dedicated office or guest room. Good for you?",
                    ],
                    "single": [
                        f"Since it’s just you, {{emoji}} **1–2 bedrooms** usually works well — 1 if you want to keep it simple, 2 if you’d like extra space or an office. What feels right?",
                        f"For a single person, {{emoji}} **1 bedroom** is often enough, but **2** gives you more flexibility (workspace, guests). Which would you prefer?",
                    ],
                },
                "extraction_keywords": ["bedroom", "bed", "room", "bhk"],
                "validation_func": self._validate_bedroom
            },
            "budget": {
                "question_templates": [
                    f"Good choice. {{emoji}} Could you share your budget range in Brazilian Real? This helps me focus on realistic options.",
                    f"Excellent. {{emoji}} What's your investment range? You can mention it in R$, thousands (k), or millions.",
                    f"Perfect. {{emoji}} What budget are you considering for this property?"
                ],
                "suggestion_templates": [
                    f"Here’s how we can work it. {{emoji}}\n\n• Use **R$** — e.g. **R$ 500k**, **R$ 1.2M**\n• Or **ranges** — e.g. “500k to 1 million”, “up to 2 million”\n• No need to be exact; a ballpark is enough to start.\n\nWhat range are you roughly in?",
                    f"No need for a precise number. {{emoji}}\n\n**Ways to say it:**\n• A **maximum** — e.g. “up to 1.5M”\n• A **range** — e.g. “800k to 1.2M”\n• In **millions** — e.g. “around 1 million”\n\nGive me a rough idea and we’ll show options that fit.",
                    f"Budget can be flexible. {{emoji}}\n\n**Examples:**\n• **R$ 400k – R$ 800k**\n• **1 to 2 million**\n• **Up to 1.5M**\n\nWhat’s your rough range? We can refine once you see some listings."
                ],
                "extraction_keywords": ["budget", "price", "cost", "investment"],
                "validation_func": self._validate_budget
            },
            "purpose": {
                "question_templates": [
                    f"Almost there! {{emoji}} Is this property for your own residence or as an investment?",
                    f"One last question. {{emoji}} Will this be your primary residence or an investment property?",
                    f"Final detail. {{emoji}} Are you looking to live in this property or use it as an investment?"
                ],
                "suggestion_templates": [
                    f"Quick distinction, {{emoji}}\n\n• **Residence** — you (or your family) will live there.\n• **Investment** — to rent out or resell later.\n\nWhich of these is closer to your plan?",
                    f"Two main paths. {{emoji}}\n\n• **Live in it** — primary residence for you/family.\n• **Rent or resell** — investment property.\n\nYou can say “to live”, “residence”, “investment”, or “to rent” — we’ll take it from there.",
                    f"To align on next steps: {{emoji}}\n\n**Own use** = you’ll live there | **Investment** = rent or sell.\n\nWhich applies to you? A short answer is enough."
                ],
                "extraction_keywords": ["purpose", "use", "for", "residence", "investment"],
                "validation_func": self._validate_purpose
            }
        }
        
        # Brazilian Major Cities (used for city detection/normalization only)
        self.brazilian_cities = {
            'são paulo': {
                'name': 'São Paulo'
            },
            'rio de janeiro': {
                'name': 'Rio de Janeiro'
            },
            'brasília': {
                'name': 'Brasília'
            }
        }
        
        # Property search API configuration
        self.search_api_url = os.getenv(
            "PROPERTY_API_URL",
            "https://bot-property-search-324285354612.europe-west1.run.app/bot-property-search",
        )
        # The external API routes requests by company domain. Using the wrong value returns:
        # "Empresa não encontrada para este domínio."
        company_domain = os.getenv("PROPERTY_API_DOMAIN", "laik.com.br")
        self.search_api_headers = {
            "Content-Type": "application/json",
            # Keep default API key for POC, but allow override via env
            "apiKey": os.getenv(
                "PROPERTY_API_KEY",
                "AIzaSyD-1z1J9Q7Q6Q1v1Q1v1Q1v1Q1v1Q1v1Q1",
            ),
            # Some deployments expect "company-domain"; others accept "domain".
            # Send both for compatibility.
            "domain": company_domain,
            "company-domain": company_domain,
            "db-version": os.getenv("PROPERTY_API_DB_VERSION", "prod"),
        }
        
        print("🤖 Brazilian Real Estate Consultant Bot initialized with ENHANCED LLM Handling")

        # Lightweight confirmation/scheduling triggers (deterministic; used to enter scheduling flow)
        self._positive_confirmation_phrases = [
            "ok", "okay", "okey", "looks good", "looks great", "this looks good", "this looks fine",
            "fine", "good", "great", "perfect", "nice", "love it", "i like it", "i like this",
            "i liked it", "i liked this", "sounds good", "works for me", "go ahead", "let's do it",
            "yes", "yep", "yeah", "sure", "alright", "all right"
        ]
        self._schedule_visit_phrases = [
            "schedule a visit", "schedule visit", "book a visit", "book visit", "visit", "tour",
            "see it", "see this", "viewing", "appointment"
        ]
    
    # ==================== SESSION MANAGEMENT ====================
    def _get_or_create_session(self, user_id: str, session_id: str = None) -> Dict:
        if session_id and session_id in self.sessions:
            existing_session = self.sessions[session_id]
            if existing_session.get('user_id') == user_id:
                return existing_session
        
        new_id = session_id or f"prop_{user_id}_{datetime.now().strftime('%H%M%S')}"
        session = {
            'id': new_id,
            'user_id': user_id,
            'created_at': datetime.now(),
            'history': [],
            'collected_data': {
                'property_type': None,
                'area': None,
                'bedroom': None,
                'budget': None,
                'purpose': None
            },
            'conversation_state': 'initial',
            'visit_details': None,
            'discard_reason': None,
            'is_qualified': False,
            'last_question': None,  # Which field we just asked about
            'follow_up_count': 0,
            'casual_count': 0,
            'last_message_time': datetime.now(),
            'search_results': None,
            'search_total': 0,
            'search_offset': 0,
            'selected_property_index': None,  # 0-based index into current search_results
            'modification_state': None,
            'budget_validation': None,
            'city_info': None
        }
        self.sessions[new_id] = session
        return session
    
    # ==================== ✨ ENHANCED: IRRELEVANT INPUT HANDLING ====================
    
    def _handle_irrelevant_input(self, session: Dict, collected: Dict) -> Dict[str, Any]:
        """
        NEW: Handle when user talks about irrelevant topics.
        Politely acknowledge and redirect to property search.
        """
        # Get a friendly casual response
        casual_response = random.choice(self.personality['responses']['casual_response'])
        
        # Determine what to ask next
        next_field = self._get_next_missing_field(collected)
        
        if next_field:
            # Ask the next question
            redirect = random.choice(self.personality['responses']['redirect'])
            question = random.choice(self.field_configs[next_field]['question_templates'])
            question = question.format(emoji=self.personality['emoji'])
            
            reply = f"{casual_response}\n\n{redirect.format(question=question)}"
        else:
            # All fields collected
            reply = f"{casual_response}\n\nNow, shall we search for properties based on your preferences?"
        
        return {
            'reply': reply,
            'response': reply,
            'collected_fields': collected.copy(),
            'search_performed': False,
            'properties_found': 0
        }
    
    # ==================== ✨ ENHANCED: CONFUSING INPUT HANDLING ====================
    
    def _handle_confusing_input(self, session: Dict, collected: Dict, llm_analysis: Dict) -> Dict[str, Any]:
        """
        NEW: Handle when user provides confusing or contradictory information.
        Ask for clarification in a friendly way.
        """
        clarification_reason = llm_analysis.get('clarification_reason', 'I want to make sure I understand correctly')
        
        # Be specific about what needs clarification
        if 'bedroom' in clarification_reason.lower():
            reply = f"I noticed you mentioned different bedroom counts. {self.personality['emoji']} Just to confirm - how many bedrooms would you like? (Please give me just one number)"
        elif 'budget' in clarification_reason.lower():
            reply = f"I see you mentioned different budget amounts. {self.personality['emoji']} Could you confirm your budget range in R$? (For example: R$ 500k or R$ 1.2M)"
        elif 'area' in clarification_reason.lower() or 'city' in clarification_reason.lower():
            reply = f"I want to make sure I search in the right location. {self.personality['emoji']} Which city would you like to focus on? (São Paulo, Rio de Janeiro, or Brasília)"
        else:
            reply = f"{clarification_reason}. {self.personality['emoji']} Could you please clarify?"
        
        return {
            'reply': reply,
            'response': reply,
            'collected_fields': collected.copy(),
            'search_performed': False,
            'properties_found': 0
        }
    
    # ==================== ✨ ENHANCED: PROPERTY DISPLAY PREFERENCES ====================
    
    async def _ask_display_preferences(self, session: Dict, collected: Dict, total_properties: int) -> Dict[str, Any]:
        """
        NEW: Ask user if they want to see properties (simplified - no multiple options).
        """
        reply = f"Great news! {self.personality['emoji']} I found **{total_properties} properties** that match your criteria.\n\n"
        reply += "Would you like me to display some properties for you? 😊"
        
        # Set state to await preference
        session['property_display_preferences'] = {
            'awaiting': True,
            'total_properties': total_properties
        }
        
        return {
            'reply': reply,
            'response': reply,
            'collected_fields': collected.copy(),
            'search_performed': True,
            'properties_found': total_properties,
            'awaiting_display_preference': True
        }
    
    async def _handle_display_preference(self, session: Dict, collected: Dict, user_message: str) -> Dict[str, Any]:
        """
        NEW: Handle user's display preference response (simplified - show top 10 by default).
        """
        user_lower = user_message.lower()
        properties = session.get('search_results', [])
        total = session.get('search_total', 0)
        
        # Check for negative responses
        if any(word in user_lower for word in ['no', 'not now', 'later', 'don\'t', 'dont']):
            reply = f"No problem! {self.personality['emoji']} Let me know when you'd like to see the properties, or if you want to modify your search criteria."
            session['property_display_preferences'] = None
            return {
                'reply': reply,
                'response': reply,
                'collected_fields': collected.copy(),
                'search_performed': True,
                'properties_found': total
            }
        
        # For any positive response, show first 5 properties
        num_to_show = min(5, len(properties))
        
        # Show properties
        properties_to_display = properties[:num_to_show]
        formatted = self._format_properties_with_images(properties_to_display)
        
        reply = f"{formatted}\n"
        
        # Build pagination counter + refinement prompt
        suggested_replies = []
        if num_to_show < total:
            reply += f"Showing **1–{num_to_show}** of **{total}** properties.\n\n"
            suggested_replies.append("▶ Next")
        else:
            reply += f"📱 **All {total} properties displayed.**\n\n"

        # Always ask the two key questions after showing properties
        reply += "Do you like any of the properties? 🏡\n\n"
        reply += "Or would you like to refine your search with more criteria such as bathrooms, parking spots, area, and amenities?"

        # Update session — mark that we are waiting for the user's post-display choice
        session['search_offset'] = num_to_show
        session['property_display_preferences'] = None
        session['awaiting_property_choice'] = True
        
        return {
            'reply': reply,
            'response': reply,
            'collected_fields': collected.copy(),
            'search_performed': True,
            'properties_found': total,
            'properties': properties_to_display,
            'suggested_replies': suggested_replies
        }
    
    async def _ask_price_filter(self, session: Dict, collected: Dict) -> Dict[str, Any]:
        """NEW: Ask user for price range filter."""
        reply = f"Perfect! {self.personality['emoji']} What price range would you like to focus on?\n\n"
        reply += "For example:\n"
        reply += "• R$ 300k - R$ 500k\n"
        reply += "• Under R$ 1M\n"
        reply += "• Above R$ 2M\n\n"
        reply += "Just tell me your preferred range!"
        
        session['property_display_preferences'] = {
            'awaiting': True,
            'filter_type': 'price_range'
        }
        
        return {
            'reply': reply,
            'response': reply,
            'collected_fields': collected.copy(),
            'search_performed': False,
            'properties_found': 0
        }
    
    # ==================== MAIN PROCESS MESSAGE ====================
    async def process_message(self, user_id: str, message: str, session_id: str = None) -> Dict[str, Any]:
        """
        Main entry point: Data-driven state machine implementation
        """
        session = self._get_or_create_session(user_id, session_id)
        
        print(f"\n" + "="*80)
        print(f"📩 NEW MESSAGE: '{message}'")
        print(f"📊 CURRENT STATE:")
        print(f"   Collected: {session['collected_data']}")
        print(f"   Last question: {session.get('last_question')}")
        print(f"="*80)
        
        # Add user message to history
        session['history'].append({"role": "user", "content": message, "timestamp": datetime.now()})

        # Step 0: Visit scheduling / display-preference micro-flows (run BEFORE LLM extraction)
        message_lower = message.lower().strip()

        # 0.1 Continue scheduling if we're already collecting visit details
        if session.get('conversation_state') in ['awaiting_property_selection', 'awaiting_visit_time', 'awaiting_slot_choice']:
            response = await self._handle_visit_scheduling_flow(session, message)
            session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
            return self._prepare_response(session, response)

        # 0.2 If we are waiting for a display preference (e.g. user just saw "Great news! I found X properties"),
        #     handle that BEFORE interpreting generic "yes" as a visit-scheduling confirmation.
        # Note: `property_display_preferences` is set to `None` after handling the user's answer.
        # Use `(x or {})` to avoid AttributeError when the key exists but is None.
        if (session.get('property_display_preferences') or {}).get('awaiting'):
            print("📊 HANDLING DISPLAY PREFERENCE")
            response = await self._handle_display_preference(session, session['collected_data'], message)
            session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
            return self._prepare_response(session, response)

        # Step 1: Pagination button / text commands (handle before LLM and before all state checks)
        _msg_stripped = message.strip()
        if session.get('search_results'):
            # ▶ Next button (exact) OR common text fallbacks
            if _msg_stripped in ['▶ Next', '▶Next', '▶ See more properties'] or any(
                phrase in message_lower for phrase in [
                    'show more', 'more properties', 'next properties', 'more results', 'see more',
                    'next page', 'show next', 'load more'
                ]
            ) or message_lower.strip() in ['next', 'more', 'next ▶', '▶']:
                session['awaiting_property_choice'] = False
                response = await self._handle_show_more_properties(session, session['collected_data'])
                session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
                return self._prepare_response(session, response)
            # ◀ Back button (exact) OR text fallbacks
            if _msg_stripped in ['◀ Back', '◀Back'] or any(
                phrase in message_lower for phrase in [
                    'go back', 'previous properties', 'prev properties', 'back to previous',
                    'show previous', 'prev page', 'back page'
                ]
            ) or message_lower.strip() in ['back', 'previous', 'prev', '◀']:
                session['awaiting_property_choice'] = False
                response = await self._handle_show_prev_properties(session, session['collected_data'])
                session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
                return self._prepare_response(session, response)

        # 0.3a If user is in the refinement free-text state, extract criteria and re-search
        if session.get('extended_state') == 'collecting':
            response = await self._handle_extended_criteria(session, session['collected_data'], message)
            session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
            return self._prepare_response(session, response)

        # 0.3b If awaiting the user's post-display choice, route through the intent classifier
        if session.get('awaiting_property_choice') and session.get('search_results'):
            response = await self._handle_property_choice(session, session['collected_data'], message)
            session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
            return self._prepare_response(session, response)

        # 0.4 If user explicitly asks to schedule a visit at any time after results, go to scheduling.
        if session.get('search_results') and self._is_schedule_visit_intent(message_lower):
            response = await self._start_visit_scheduling(session)
            session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
            return self._prepare_response(session, response)
        
        # Step 1.5: Check for property selection when properties are displayed
        # This must happen BEFORE LLM extraction to avoid misinterpreting "i like the 2 one" as bedroom count
        if session.get('search_results') and session.get('search_offset', 0) >= 0:
            # Check if user is selecting a property (e.g., "i like the 2 one", "property 2", "the 2nd one")
            property_idx = self._extract_property_choice_index(message_lower)
            if property_idx is not None:
                # Check if it's a valid property number (1-20 range)
                max_properties = len(session.get('search_results', []))
                if 0 <= property_idx < max_properties:
                    # User is selecting a property, start visit scheduling
                    session['selected_property_index'] = property_idx
                    response = await self._start_visit_scheduling(session)
                    session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
                    return self._prepare_response(session, response)
        
        # Step 2: Check for casual conversation (only if we're not in middle of asking something)
        if not session.get('last_question'):
            casual_check = await self._check_casual_conversation(message, session)
            if casual_check:
                response = casual_check
                session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
                return self._prepare_response(session, response)

        # Step 3: LLM EXTRACTION (Understanding Layer)
        llm_analysis = await self._analyze_message_with_llm(message, session)
        print(f"🔍 LLM Analysis Result: {llm_analysis}")
        
        # ✨ Step 3.5: (NO HARD "irrelevant" gate) – we always try to interpret the message.
        # Only if the LLM itself is very unsure (low confidence + needs_clarification)
        # do we explicitly ask the user to clarify.
        
        # ✨ ENHANCED: Step 3.6: Check for confusing input needing clarification (ONLY if truly low confidence)
        # Medium/high confidence is fine - LLM is smart enough to extract from messy input.
        if llm_analysis.get('needs_clarification') and llm_analysis.get('confidence') == 'low':
            print("⚠️ TRULY UNCLEAR INPUT - Asking for clarification (rare case)")
            response = self._handle_confusing_input(session, session['collected_data'], llm_analysis)
            session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
            return self._prepare_response(session, response)
        
        # ✨ Step 3.7: Handle pure modification intent (user wants to change a field, but no new value yet)
        try:
            modification_target = llm_analysis.get('modification_target')
            extracted_info = llm_analysis.get('extracted_info', {}) or {}
        except Exception:
            modification_target = None
            extracted_info = {}
        
        if modification_target in ('area', 'bedroom', 'budget', 'purpose') and not extracted_info.get(modification_target):
            print(f"🔁 Detected modification intent for '{modification_target}' without new value. Asking user for the new value.")
            # Graceful, field-specific follow-up, without keyword checks on the raw message.
            emoji = self.personality['emoji']
            if modification_target == 'area':
                reply = f"Of course. {emoji} What new location do you have in mind?"
            elif modification_target == 'bedroom':
                reply = f"No problem. {emoji} What new number of bedrooms are you thinking about now?"
            elif modification_target == 'budget':
                reply = f"Got it. {emoji} What new budget range would you like to consider?"
            else:  # purpose
                reply = f"Sure. {emoji} Will this now be mainly to live in, or as an investment?"
            
            session['last_question'] = modification_target
            session['conversation_state'] = 'collecting_info'
            response = {
                'reply': reply,
                'collected_fields': session['collected_data'].copy(),
                'search_performed': False,
                'properties_found': 0
            }
            session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
            return self._prepare_response(session, response)
        
        # Step 4: EXTRACT EVERYTHING from LLM (Data Collection)
        extracted_data = self._extract_all_data_from_llm(llm_analysis, session)
        print(f"📦 Extracted Data: {extracted_data}")
        
        # Step 5: MERGE extracted data into session (State Update)
        self._merge_extracted_data(extracted_data, session)
        collected = session['collected_data']
        print(f"🔄 After merging: {collected}")
        
        # Step 6: DATA-DRIVEN STATE TRANSITION (Control Layer)
        previous_field = session.get('last_question')  # before determine_next_action may clear it
        next_action = self._determine_next_action(session, llm_analysis, extracted_data)
        print(f"🎯 Next Action: {next_action}")
        
        # Helper: decide if we should respond with a SUGGESTION-style follow-up for this field.
        # When moving to a *new* field (e.g. user just answered bedroom, now we ask budget), do NOT
        # use the previous message's "maybe"/"not sure" to trigger suggestion for the new field.
        def _should_use_suggestion(field: str, message_about_field: Optional[str] = None) -> bool:
            # LLM signal: user_state + unsure_fields
            try:
                user_state = (llm_analysis or {}).get("user_state")
                unsure_fields = (llm_analysis or {}).get("unsure_fields") or []
                if user_state in ("unsure", "exploring") and field in unsure_fields:
                    return True
            except Exception:
                pass
            # Bedroom: if we have household_hint (family/kids), use suggestion for bedroom only.
            if field == "bedroom":
                hint = (llm_analysis or {}).get("extracted_info") or {}
                if hint.get("household_hint") or session.get("household_hint"):
                    return True
            # Only use message-based "seems unsure" when the message was *about* this field.
            # E.g. "maybe 3 bedroom" was about bedroom; don't use it to show budget suggestion.
            if message_about_field is not None and message_about_field != field:
                return False
            return self._user_seems_unsure(message)
        
        # Step 7: Execute the determined action
        acknowledgment = None  # e.g. {"field": "bedroom", "value": "3-4"} to prepend "Got it, 3-4 bedrooms. "
        if next_action['type'] == 'ask_question':
            field = next_action['field']
            if _should_use_suggestion(field):
                response = await self._ask_question_with_suggestion(session, field, llm_analysis)
            else:
                response = await self._ask_question(session, field, acknowledgment=None)
        elif next_action['type'] == 'validate_budget':
            response = await self._validate_budget_with_ranges(session, collected, llm_analysis)
        elif next_action['type'] == 'search_properties':
            response = await self._search_and_display_properties(session, collected)
        elif next_action['type'] == 'handle_modification':
            response = await self._handle_modification_flow(session, collected, llm_analysis)
        elif next_action['type'] == 'fallback_ask':
            response = await self._ask_next_missing_field(session)
        elif next_action['type'] == 'clear_last_question':
            # Just answered previous_field; acknowledge it and ask next question
            acknowledgment = None
            if previous_field and collected.get(previous_field):
                acknowledgment = {'field': previous_field, 'value': collected.get(previous_field)}
            next_action2 = self._determine_next_action(session, llm_analysis, extracted_data)
            print(f"🎯 Next Action (after clearing): {next_action2}")
            if next_action2['type'] == 'ask_question':
                field2 = next_action2['field']
                # Message was answering previous_field (e.g. bedroom), not field2 (e.g. budget).
                if _should_use_suggestion(field2, message_about_field=previous_field):
                    response = await self._ask_question_with_suggestion(session, field2, llm_analysis)
                else:
                    response = await self._ask_question(session, field2, acknowledgment=acknowledgment)
            elif next_action2['type'] == 'validate_budget':
                response = await self._validate_budget_with_ranges(session, collected, llm_analysis)
            else:
                response = await self._ask_next_missing_field(session)
        else:
            # Fallback
            response = await self._ask_next_missing_field(session)
        
        # Step 8: Save session state
        session['history'].append({"role": "assistant", "content": response['reply'], "timestamp": datetime.now()})
        session['is_qualified'] = self._all_fields_collected(collected)
        self.sessions[session['id']] = session
        
        print(f"📤 Response: {response['reply'][:100]}...")
        print("="*80 + "\n")
        
        return self._prepare_response(session, response)

    # ==================== VISIT SCHEDULING (Lightweight, deterministic + LLM extraction) ====================
    def _is_positive_confirmation(self, message_lower: str) -> bool:
        """Detect a positive confirmation like 'ok', 'looks good', 'i like it'."""
        if not message_lower:
            return False

        # Avoid obvious false positives
        if any(neg in message_lower for neg in ["don't like", "do not like", "not good", "not ok"]):
            return False

        return any(phrase in message_lower for phrase in self._positive_confirmation_phrases)

    def _is_schedule_visit_intent(self, message_lower: str) -> bool:
        """Detect explicit visit scheduling intent."""
        if not message_lower:
            return False
        return any(phrase in message_lower for phrase in self._schedule_visit_phrases)

    def _extract_property_choice_index(self, message_lower: str) -> Optional[int]:
        """
        Extract a property choice from user text.
        Accepts:
          - '1'
          - 'property 2'
          - '#3'
          - 'option 4'
          - 'i like the 2 one'
          - 'the 2nd one'
          - 'i like 2,3' / '2 and 3' (will pick the first number)
        Returns 0-based index.
        """
        if not message_lower:
            return None

        # Check for phrases like "i like the 2 one", "the 2 one", "2nd one", "2 one"
        # This pattern matches: (like|prefer|want|choose|pick|select) + (the|a|an)? + number + (one|property|option|listing)?
        property_selection_pattern = r'(?:like|prefer|want|choose|pick|select|interested|love|fancy)\s+(?:the|a|an)?\s*(\d{1,2})(?:\s*(?:one|property|option|listing|st|nd|rd|th))?'
        m = re.search(property_selection_pattern, message_lower)
        if m:
            try:
                num = int(m.group(1))
                if 1 <= num <= 20:  # Valid property number range
                    return num - 1
            except Exception:
                pass

        # Check for explicit property mentions: 'property 2', '#3', 'option 4', etc.
        m = re.search(r'(?:property|option|listing|#|number)\s*(\d{1,2})', message_lower)
        if m:
            try:
                num = int(m.group(1))
                if 1 <= num <= 20:
                    return num - 1
            except Exception:
                pass

        # Handle inputs with multiple numbers like "2,3", "2 and 3", "2 or 3":
        # we take the FIRST reasonable number as the primary choice.
        multi_nums = re.findall(r'\b(\d{1,2})\b', message_lower)
        if multi_nums:
            for n in multi_nums:
                try:
                    num = int(n)
                    if 1 <= num <= 20:
                        return num - 1
                except Exception:
                    continue

        # Last resort: check for standalone "the 2", "2nd", "2 one" patterns.
        if re.search(r'(?:the|a|an)\s+(\d{1,2})(?:\s*(?:one|property|option|listing|st|nd|rd|th))?', message_lower):
            m = re.search(r'(?:the|a|an)\s+(\d{1,2})', message_lower)
            if m:
                try:
                    num = int(m.group(1))
                    if 1 <= num <= 20:
                        return num - 1
                except Exception:
                    pass

        return None

    async def _extract_visit_datetime_with_llm(self, message: str) -> Dict[str, Any]:
        """
        Use LLM to extract a day/date/time preference from free text.
        Stores best-effort structured output; downstream human can confirm.
        Falls back silently when LLM is unavailable (quota/key issues).
        """
        # If LLM has been disabled due to a previous fatal error, skip directly to fallback.
        if getattr(self, "_llm_available", True) is False:
            return {"has_availability": False}

        try:
            prompt = f"""
Extract visit scheduling preferences from the user's message.

USER MESSAGE: "{message}"

Return JSON with:
{{
  "has_availability": true/false,
  "date_text": "raw date/day phrase or null",
  "time_text": "raw time phrase or null",
  "datetime_iso": "ISO datetime if clearly specified, else null",
  "time_window": "morning|afternoon|evening|night|null",
  "notes": "any extra constraints like 'after 6pm' or 'weekends only' or null"
}}
Only output valid JSON.
"""

            try:
                resp = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You extract structured scheduling info. Be conservative; if uncertain, use null."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                content = resp.choices[0].message.content
            except AttributeError:
                # Back-compat
                resp = await self.client.ChatCompletion.acreate(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You extract structured scheduling info. Be conservative; if uncertain, use null."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1
                )
                content = resp.choices[0].message.content

            data = json.loads(content)
            if not isinstance(data, dict):
                return {"has_availability": False}
            return data
        except Exception as e:
            # On quota/key errors, disable further LLM calls for this instance to avoid log spam.
            msg = str(e).lower()
            if any(
                token in msg
                for token in [
                    "insufficient_quota",
                    "exceeded your current quota",
                    "didn't provide an api key",
                    "error code: 401",
                ]
            ):
                # Cache the flag on the instance.
                self._llm_available = False
                print("PropertyConsultant notice: LLM unavailable; using simple datetime fallback.")
            else:
                # Shorten generic errors.
                print(f"⚠️ Visit datetime extraction error: {str(e)[:200]}")
            return {"has_availability": False}

    async def _start_visit_scheduling(self, session: Dict) -> Dict[str, Any]:
        """Entry point when user confirms they like the results and wants to proceed."""
        results = session.get('search_results') or []
        if not results:
            return {
                'reply': f"Understood. {self.personality['emoji']} Before we schedule, let me show you some matching properties first. What city or neighborhood are you interested in?",
                'collected_fields': session['collected_data'].copy(),
                'search_performed': False,
                'properties_found': 0
            }

        # If selection already exists, ask time directly.
        if session.get('selected_property_index') is not None:
            session['conversation_state'] = 'awaiting_visit_time'
            selected_num = session['selected_property_index'] + 1
            return {
                'reply': f"Perfect. {self.personality['emoji']} For **property #{selected_num}**, what day and time works best for your visit?",
                'collected_fields': session['collected_data'].copy(),
                'search_performed': False,
                'properties_found': len(results)
            }

        # Otherwise ask which one.
        session['conversation_state'] = 'awaiting_property_selection'
        return {
            'reply': f"Great. {self.personality['emoji']} Which property would you like to visit? Please reply with the **property number** (1-{min(10, len(results))}).",
            'collected_fields': session['collected_data'].copy(),
            'search_performed': False,
            'properties_found': len(results)
        }

    async def _handle_visit_scheduling_flow(self, session: Dict, message: str) -> Dict[str, Any]:
        """Two-step flow: pick property number -> provide availability -> confirm."""
        results = session.get('search_results') or []
        message_lower = (message or "").lower().strip()

        if session.get('conversation_state') == 'awaiting_property_selection':
            idx = self._extract_property_choice_index(message_lower)
            if idx is None:
                return {
                    'reply': f"I can schedule that. {self.personality['emoji']} Which **property number** would you like to visit? (Example: '2')",
                    'collected_fields': session['collected_data'].copy(),
                    'search_performed': False,
                    'properties_found': len(results)
                }

            max_pick = min(10, len(results))
            if idx < 0 or idx >= max_pick:
                return {
                    'reply': f"Thanks. {self.personality['emoji']} Please choose a property number between **1 and {max_pick}**.",
                    'collected_fields': session['collected_data'].copy(),
                    'search_performed': False,
                    'properties_found': len(results)
                }

            session['selected_property_index'] = idx
            session['conversation_state'] = 'awaiting_visit_time'
            return {
                'reply': f"Excellent choice. {self.personality['emoji']} What day and time works best for your visit to **property #{idx+1}**?",
                'collected_fields': session['collected_data'].copy(),
                'search_performed': False,
                'properties_found': len(results)
            }

        if session.get('conversation_state') == 'awaiting_visit_time':
            # Use LLM to extract day/date/time from the user's message
            extracted = await self._extract_visit_datetime_with_llm(message)
            has_availability = bool(extracted.get("has_availability"))

            if not has_availability:
                selected_num = (session.get('selected_property_index') or 0) + 1
                return {
                    'reply': f"Got it. {self.personality['emoji']} Please share a **day + time window** for **property #{selected_num}** (for example: 'Friday after 6pm' or 'Saturday morning').",
                    'collected_fields': session['collected_data'].copy(),
                    'search_performed': False,
                    'properties_found': len(results)
                }

            idx = session.get('selected_property_index')
            prop = results[idx] if (idx is not None and 0 <= idx < len(results)) else None
            # Store availability + generate prototype slots
            session['visit_details'] = {
                'selected_property_number': (idx + 1) if idx is not None else None,
                'availability_raw': message,
                'availability_extracted': extracted,
                'property_name': (prop or {}).get('name') or (prop or {}).get('title'),
                'timestamp': datetime.now().isoformat()
            }
            session['conversation_state'] = 'visit_scheduled'

            # Build a brief acknowledgment of parsed availability (if any)
            ack_bits = []
            if extracted.get("date_text"):
                ack_bits.append(f"date: {extracted.get('date_text')}")
            if extracted.get("time_text"):
                ack_bits.append(f"time: {extracted.get('time_text')}")
            if extracted.get("time_window"):
                ack_bits.append(f"window: {extracted.get('time_window')}")
            ack_text = ""
            if ack_bits:
                ack_text = " (noted: " + "; ".join(ack_bits) + ")"

            prop_label = f"property #{idx+1}" if idx is not None else "the property"
            return {
                'reply': (
                    f"Perfect. {self.personality['emoji']} I noted your availability for {prop_label}{ack_text}. "
                    f"An agent will contact you shortly to confirm the visit.\n\n"
                    f"Anything else you'd like to change in your search criteria?"
                ),
                'collected_fields': session['collected_data'].copy(),
                'search_performed': False,
                'properties_found': len(results)
            }

        if session.get('conversation_state') == 'awaiting_slot_choice':
            # This state is no longer used (slots removed). Confirm and exit.
            session['conversation_state'] = 'visit_scheduled'
            return {
                'reply': f"Thanks. {self.personality['emoji']} An agent will contact you shortly to confirm the visit.",
                'collected_fields': session['collected_data'].copy(),
                'search_performed': False,
                'properties_found': len(results)
            }

        # Fallback (shouldn't happen)
        session['conversation_state'] = None
        return {
            'reply': f"Understood. {self.personality['emoji']} Would you like to schedule a visit? If yes, tell me which property number.",
            'collected_fields': session['collected_data'].copy(),
            'search_performed': False,
            'properties_found': len(results)
        }
    
    def _prepare_response(self, session: Dict, response: Dict) -> Dict[str, Any]:
        """Prepare standardized response format."""
        return {
            **response,
            'session_id': session['id'],
            'collected_fields': session['collected_data'].copy(),
            'is_qualified': session['is_qualified'],
            'search_performed': response.get('search_performed', False),
            'properties_found': response.get('properties_found', 0),
            'properties': response.get('properties', []),
            'search_criteria': response.get('search_criteria', {})
        }
    
    # ==================== DATA-DRIVEN STATE MACHINE METHODS ====================
    def _extract_all_data_from_llm(self, llm_analysis: Dict, session: Dict) -> Dict[str, Any]:
        """
        Extract ALL possible data from LLM analysis.
        Focus on extraction, not intent classification. Bedroom and other fields come from LLM only; no extra guards.
        """
        extracted_info = llm_analysis.get('extracted_info', {})
        
        # Start with LLM extractions
        result = {}

        # Property type extraction (supports multiple types, like areas).
        prop_type_list = extracted_info.get("property_type_list")
        if isinstance(prop_type_list, list) and prop_type_list:
            result["property_type_list"] = prop_type_list
        if extracted_info.get("property_type"):
            result["property_type"] = extracted_info["property_type"]
        # If list given but no primary, derive primary from first list item
        if not result.get("property_type") and result.get("property_type_list"):
            result["property_type"] = result["property_type_list"][0]

        # Area extraction (with support for multiple areas).
        # IMPORTANT: Trust the LLM completely here. Do NOT try to infer or
        # override the primary area from the list or from conversation history.
        # If the LLM leaves `area` as null (for example, when the user is asking
        # "which is better between X and Y"), we keep it null so the state
        # machine treats AREA as still being discussed.
        areas = extracted_info.get("areas")
        if isinstance(areas, list) and areas:
            result["areas"] = areas
        if extracted_info.get("area"):
            result["area"] = extracted_info["area"]
        
        # Extract other fields (bedroom, budget, purpose) exactly as the LLM returned them.
        # IMPORTANT: Do not "fix" or reinterpret these values in Python. The LLM is the brain here.
        # If the LLM leaves a field null or only fills bedroom_list, keep it that way so the state
        # machine and follow-up questions can handle it. Do NOT derive bedroom from bedroom_list or
        # convert budget into bedroom based on keywords – that logic must live in the LLM prompt and
        # examples, not here.
        for field in ['bedroom', 'budget', 'purpose']:
            if extracted_info.get(field):
                result[field] = extracted_info[field]

        # Household hint (for suggestion flow only; not sent to API)
        household_hint = extracted_info.get('household_hint')
        if household_hint and str(household_hint).strip().lower() not in ('null', 'none', ''):
            result['household_hint'] = str(household_hint).strip()
        
        return result
    
    def _merge_extracted_data(self, extracted_data: Dict, session: Dict):
        """
        Merge extracted data into session state.
        REPLACE existing values (allow corrections).
        household_hint is stored on session only (used for suggestions, not API).
        """
        collected = session['collected_data']
        api_fields = set(self.REQUIRED_FIELDS) | {'areas', 'property_type_list'}

        for field, value in extracted_data.items():
            if value is None or value == '' or str(value).strip().lower() in ('null', 'none'):
                continue
            # Store household_hint on session for suggestion flow only
            if field == 'household_hint':
                session['household_hint'] = value
                continue
            if field not in api_fields and field != 'household_hint':
                continue
            old_value = collected.get(field)
            collected[field] = value
            if old_value != value:
                print(f"🔄 Updated {field}: '{old_value}' → '{value}'")
            if field == 'area':
                self._detect_city_info(value, session)
    
    def _sync_last_question(self, session: Dict):
        """
        Clear last_question if it was just answered.
        PURE DATA-DRIVEN: Check if the field we asked about is now filled.
        """
        last_question = session.get('last_question')
        if last_question:
            field_value = session['collected_data'].get(last_question)
            if field_value is not None and field_value != '':
                print(f"✅ Answered last question ({last_question}): '{field_value}'")
                session['last_question'] = None
    
    def _determine_next_action(self, session: Dict, llm_analysis: Dict, extracted_data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Data-driven state transition.
        Only treat the current question as answered if the user provided a value *this turn* (in extracted_data).
        If we're waiting for a new value (e.g. "what new location?") and user said "suggest something", stay on that field.
        """
        collected = session['collected_data']
        modification_state = session.get('modification_state')
        extracted_data = extracted_data or {}
        
        print(f"🔄 DETERMINE NEXT ACTION:")
        print(f"   Collected data: {collected}")
        print(f"   Modification state: {modification_state}")
        print(f"   Last question: {session.get('last_question')}")
        
        # 1. Check for modifications first (special state)
        if modification_state:
            print(f"   → Action: handle_modification (special state)")
            return {'type': 'handle_modification'}
        
        # 2. Check if we're in middle of asking a question
        last_question = session.get('last_question')
        if last_question:
            field_value = collected.get(last_question)
            if field_value is None or field_value == '':
                # Question NOT answered yet - ask again or clarify
                print(f"   → Action: ask_question (re-ask {last_question}, not answered)")
                return {'type': 'ask_question', 'field': last_question}
            # Field has a value: only clear if the user provided it *this turn* (e.g. after "what new location?" they said "Rio").
            # If they said "suggest something" we got no new value this turn → stay on same field and show suggestion.
            if extracted_data.get(last_question) is not None and str(extracted_data.get(last_question)).strip() not in ('', 'null', 'none'):
                print(f"   → Action: clear_last_question (answered {last_question}: {field_value})")
                session['last_question'] = None
            else:
                print(f"   → Action: ask_question (re-ask {last_question}, no new value this turn)")
                return {'type': 'ask_question', 'field': last_question}
        
        # 3. Check what fields are still missing (in proper order)
        missing_fields = self._get_missing_fields_in_order(collected)
        print(f"   Missing fields in order: {missing_fields}")
        
        if missing_fields:
            next_field = missing_fields[0]
            print(f"   → Action: ask_question ({next_field} is next)")
            return {'type': 'ask_question', 'field': next_field}
        
        # 4. ALL fields collected - validate budget
        if self._all_fields_collected(collected):
            print(f"   → Action: validate_budget (all fields collected)")
            return {'type': 'validate_budget'}
        
        # 5. Fallback (shouldn't happen)
        print(f"   → Action: fallback_ask")
        return {'type': 'fallback_ask'}
    
    def _all_fields_collected(self, collected: Dict) -> bool:
        """Check if all required fields have non-empty values."""
        for field in self.REQUIRED_FIELDS:
            value = collected.get(field)
            if value is None or value == '' or (isinstance(value, str) and value.lower() == 'not specified'):
                return False
        return True
    
    def _get_missing_fields_in_order(self, collected: Dict) -> List[str]:
        """Get missing fields in conversation order."""
        missing = []
        for field in self.FIELD_ORDER:
            if collected.get(field) is None:
                missing.append(field)
        return missing
    
    # ==================== HELPER METHOD ====================
    def _get_next_missing_field(self, collected: Dict) -> Optional[str]:
        """Get the next missing field in conversation order."""
        missing_fields = self._get_missing_fields_in_order(collected)
        return missing_fields[0] if missing_fields else None
    
    def _user_seems_unsure(self, message: str) -> bool:
        """Detect if the user is expressing uncertainty, doubts, or indecision (so we can offer suggestions)."""
        if not message or not isinstance(message, str):
            return False
        msg = message.lower().strip()
        unsure_phrases = [
            "not sure", "not really sure", "i'm not sure", "im not sure", "no idea", "have no idea",
            "doubts", "have doubts", "i have doubts", "unsure", "confused", "don't know", "dont know",
            "not certain", "uncertain", "not decided", "haven't decided", "still thinking",
            "maybe", "kind of", "a bit overwhelming", "so many options", "not sure yet",
            "not sure about", "unsure about", "confused about", "doubt about", "regarding to this",
            # User explicitly asking for more suggestions/options instead of choosing
            "more name", "more names", "any more name", "any more names",
            "more options", "few more", "few more options", "another option", "other options"
        ]
        return any(phrase in msg for phrase in unsure_phrases)

    async def _ask_question_with_suggestion(
        self, session: Dict, field: str, llm_analysis: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Ask for a field with helpful suggestions (used when user seems unsure or indecisive).
        Stays on property-search flow; no off-track redirects.
        """
        config = self.field_configs.get(field, {})
        suggestion_templates = config.get('suggestion_templates', [])
        emoji = self.personality['emoji']

        # For bedroom: use household hint from LLM/session if present (family, friends, kids)
        if field == "bedroom" and (llm_analysis or session.get('household_hint')):
            extracted = (llm_analysis or {}).get('extracted_info') or {}
            household_hint = extracted.get('household_hint') or session.get('household_hint')
            hint_templates = config.get('suggestion_templates_with_hint', {})
            if household_hint:
                h = str(household_hint).lower()
                if 'family' in h or 'kids' in h or 'child' in h or '5' in h or 'four' in h or 'five' in h:
                    if hint_templates.get('family'):
                        t = hint_templates['family']
                        reply = (random.choice(t) if isinstance(t, list) else t).format(emoji=emoji)
                        session['last_question'] = field
                        session['conversation_state'] = 'collecting_info'
                        return {
                            'reply': reply,
                            'collected_fields': session['collected_data'].copy(),
                            'search_performed': False,
                            'properties_found': 0
                        }
                if 'friend' in h or 'roommate' in h or 'share' in h:
                    if hint_templates.get('friends'):
                        t = hint_templates['friends']
                        reply = (random.choice(t) if isinstance(t, list) else t).format(emoji=emoji)
                        session['last_question'] = field
                        session['conversation_state'] = 'collecting_info'
                        return {
                            'reply': reply,
                            'collected_fields': session['collected_data'].copy(),
                            'search_performed': False,
                            'properties_found': 0
                        }
                if 'couple' in h or 'two' in h:
                    if hint_templates.get('couple'):
                        t = hint_templates['couple']
                        reply = (random.choice(t) if isinstance(t, list) else t).format(emoji=emoji)
                        session['last_question'] = field
                        session['conversation_state'] = 'collecting_info'
                        return {
                            'reply': reply,
                            'collected_fields': session['collected_data'].copy(),
                            'search_performed': False,
                            'properties_found': 0
                        }

        if suggestion_templates:
            reply = random.choice(suggestion_templates).format(emoji=emoji)
        else:
            # Fallback to normal question
            templates = config.get('question_templates', [f"Tell me about {field}?"])
            reply = random.choice(templates).format(emoji=emoji)

        session['last_question'] = field
        session['conversation_state'] = 'collecting_info'
        return {
            'reply': reply,
            'collected_fields': session['collected_data'].copy(),
            'search_performed': False,
            'properties_found': 0
        }

    async def _ask_question(self, session: Dict, field: str, acknowledgment: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Ask a specific field question. Optionally prepend an acknowledgment of the previous answer (e.g. "Got it, 3-4 bedrooms. ").
        """
        config = self.field_configs.get(field, {})
        templates = config.get('question_templates', [f"Tell me about {field}?"])
        
        reply = random.choice(templates).format(emoji=self.personality['emoji'])
        if acknowledgment and acknowledgment.get('field') and acknowledgment.get('value'):
            prev_field = acknowledgment['field']
            prev_value = str(acknowledgment['value']).strip()
            if prev_field == 'bedroom':
                prefix = f"Got it, {prev_value} bedrooms. "
            else:
                prefix = f"Got it, {prev_value}. "
            reply = prefix + reply
        
        # Update state
        session['last_question'] = field
        session['conversation_state'] = 'collecting_info'
        
        return {
            'reply': reply,
            'collected_fields': session['collected_data'].copy(),
            'search_performed': False,
            'properties_found': 0
        }
    
    async def _ask_next_missing_field(self, session: Dict) -> Dict[str, Any]:
        """
        Fallback: Ask the next missing field.
        """
        collected = session['collected_data']
        missing_fields = self._get_missing_fields_in_order(collected)
        next_field = missing_fields[0] if missing_fields else None
        
        if next_field:
            return await self._ask_question(session, next_field)
        else:
            # All collected but not validated yet
            return await self._validate_budget_with_ranges(session, collected, {})
    
    # ==================== LLM ANALYSIS (Understanding Layer) ====================
    async def _analyze_message_with_llm(self, message: str, session: Dict) -> Dict[str, Any]:
        """
        LLM for UNDERSTANDING only.
        Focus on extraction, not intent classification.
        Falls back to rule-based extraction when LLM is unavailable.
        """
        # Respect cached fatal-error flag to avoid repeated noisy failures.
        if getattr(self, "_llm_available", True) is False:
            return self._fallback_extraction(message, session)

        try:
            conversation_context = self._get_conversation_context(session)
            collected_data = session['collected_data']
            last_question = session.get('last_question')
            prompt = self._build_extraction_prompt(message, conversation_context, collected_data, last_question)
            
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are Aira, a Brazilian real estate expert. Extract property information from user messages. Focus on EXTRACTION, not intent classification."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,  # Low temperature for consistent extraction
                    response_format={"type": "json_object"}
                )
                llm_response = response.choices[0].message.content
            except AttributeError:
                response = await self.client.ChatCompletion.acreate(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are Aira, a Brazilian real estate expert. Extract property information from user messages. Focus on EXTRACTION, not intent classification."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1
                )
                llm_response = response.choices[0].message.content
            
            analysis = json.loads(llm_response)
            return analysis
            
        except Exception as e:
            msg = str(e).lower()
            if any(
                token in msg
                for token in [
                    "insufficient_quota",
                    "exceeded your current quota",
                    "didn't provide an api key",
                    "error code: 401",
                ]
            ):
                self._llm_available = False
                print("PropertyConsultant notice: LLM unavailable; using rule-based extraction.")
            else:
                print(f"⚠️ LLM analysis error: {str(e)[:200]}")
            return self._fallback_extraction(message, session)
    
    def _build_extraction_prompt(self, message: str, context: str, collected_data: Dict, last_question: Optional[str] = None) -> str:
        """Build prompt focused on EXTRACTION with SMART property and bedroom understanding."""
        
        prompt = f"""
        EXTRACT property information from this user message.
        
        **CURRENT QUESTION (field we are asking about):** {last_question or 'none'}
        When this is "bedroom", the user might answer with family info (e.g. "I have 4 children", "you suggest"). In that case the number is PEOPLE count, NOT bedroom count. Always set bedroom to null, household_hint to "family", user_state to "unsure", unsure_fields to ["bedroom"].
        
        ✨ ENHANCED INSTRUCTIONS:
        
        1. **SMART PROPERTY NUMBER EXTRACTION:**
        - Users may refer to properties using numbers: "i like 2 one", "the 2nd one", "property 2"
        - ALWAYS extract property numbers when mentioned (1-20 range)
        - "2 one", "2nd one", "property 2", "#2" all mean property #2
        - Even in confusing speech like "ohk not like i like the 2 one" → STILL extract property 2
        
        2. **MULTIPLE AREAS / LOCATIONS:**
        - Users may mention more than one area or city: "São Paulo and Campinas", "Pinheiros or Moema"
        - Extract ALL distinct areas into a list: ["São Paulo", "Campinas"]
        - Also provide a primary area (the first one that seems most important) in `area`
        - Sometimes they will explicitly ask you to compare options: "São Paulo or Campinas, which is better for a family?", "Pinheiros, Vila Madalena or Moema – which is better for bachelors and nightlife?"
          - In these cases, still extract all areas into `areas`. You may leave `area` null or pick the best default primary based on context.
          - Use **household_hint** ("family", "friends", "couple") and lifestyle words ("nightlife", "quiet", "schools", "work", "safety") so the bot can later explain pros/cons in suggestions.
          - Set `user_state` = "unsure" or "exploring" and include "area" in `unsure_fields` so the bot stays on AREA and can suggest which option fits better (instead of jumping to the next field).
        
        3. **FLEXIBLE BEDROOM EXPRESSIONS:**
        - Users can express bedrooms in many ways:
          - "1, 2, 3 bedrooms"
          - "two to three rooms"
          - "up to 3 bedrooms"
          - "maybe 5"
        - Extract a **bedroom_list** with all concrete numbers you can find, e.g. [1,2,3]
        - Extract a **bedroom_range** when user clearly gives a range, e.g. "2-3" for "two to three"
        - Also provide a single **bedroom** value:
          - If there is a range, bedroom = "2-3"
          - If there is a list, bedroom = the most representative single number (often the higher end)
        
        4. **UNDERSTAND SEARCH CONTEXT:**
        - Users talk about "last search", "previous results", "first search" 
        - These are just references to properties they've seen
        - Still extract the property number confidently
        
        5. **USER STATE & UNSURE FIELDS (for flexible follow-ups):**
        - Determine if the user is CONFIDENT or UNSURE/EXPLORING based on the whole message and context, not just single words.
        - Set `user_state`:
          - "decisive" → user clearly answers or chooses (e.g. gives a city, bedroom count, budget range, or purpose).
          - "unsure" → user expresses confusion, doubt, or is asking for ideas/suggestions instead of choosing.
          - "exploring" → user is asking for more options, details, or examples (e.g. "give me a few names", "any more options", "what areas would you suggest?").
        - Set `unsure_fields` to list the specific fields they are unsure about (e.g. ["area"], ["bedroom"], ["area","budget"]):
          - If they say "I don't have a specific name in mind" after being asked about area → user_state = "unsure", unsure_fields = ["area"].
          - If they say "I don't know, maybe 2 or 3 bedrooms, what do you think?" → user_state = "unsure", unsure_fields = ["bedroom"].
          - If they say "I'm still thinking about area and budget" → unsure_fields = ["area","budget"].
        - These labels will be used so the bot can ask SUGGESTION-STYLE follow-up questions instead of repeating rigid questions.
        
        6. **RELEVANCE & STAY ON TRACK (property search only):**
        - "I want to see properties", "properties", "show properties", "some properties", and common typos (e.g. "peorpeties", "proeprties") are RELEVANT (is_relevant: true). They mean the user wants to search; do not set needs_clarification for these.
        - When the user says they are unsure, have doubts, or don't know (e.g. "not sure", "i have doubts", "no idea"), treat as is_relevant: true and extract whatever partial info you can; do NOT set needs_clarification just because they're indecisive.
        
        7. **HOUSEHOLD / LIFESTYLE HINTS (for better suggestions):**
        - If the user mentions who will use the property, extract **household_hint**: "family" (family of 4/5, with kids, family neighbourhood), "friends" (friends, roommates, sharing), "couple" (couple, just us two), "single" (bachelor / living alone). Use a single word when possible. This helps suggest bedroom counts.
        - If the user says they are a **bachelor** or clearly living alone (e.g. "I am bachelor", "I'll live there alone", "just me"), set **household_hint** = "single". Do NOT set "couple" for these messages.
        - If the user gives a family description with counts (e.g. "family of 4", "2 adults and 2 kids", "we are 4 members", "family of 2 members"):
          - Keep using **household_hint** = "family".
          - Also try to infer **family_size** as the total number of people, e.g. "4" or "2".
          - If it is ambiguous, leave family_size null.
        - Never put family_size into bedroom or bedroom_list. It is only used so the bot can make smarter bedroom suggestions.
        
        8. **VERY IMPORTANT: KIDS / FAMILY NUMBERS vs BEDROOM NUMBERS**
        - Users often say things like "we are a family of 5", "i have three kids", "i have 4 children you suggest", "we are two adults and two children".
        - In those cases, the numbers describe **people**, not bedrooms. NEVER put that number in bedroom or bedroom_list.
        - When the message talks about kids/children/family (with or without a number) OR asks "you suggest" about bedrooms:
          - Set **household_hint** = "family" (or "friends"/"couple" if that fits).
          - Set **bedroom** = null and **bedroom_list** = [].
          - Set **user_state** = "unsure" and **unsure_fields** = ["bedroom"] so the bot can offer a suggestion.
        - Only set bedroom when the user clearly states a bedroom count (e.g. "we want 3 bedrooms", "2 or 3 bedrooms is fine" without "you suggest" or family-only context).
        - **However, when the CURRENT QUESTION is "bedroom" and the user simply answers with a bare number or a clear bedroom phrase, treat it as a direct bedroom answer, not household size**:
          - Examples: "1", "2", "3", "4", "5", "3 bedrooms", "2 bedroom", "2 or 3 bedrooms", "1-2 bedrooms".
          - In those cases, set **bedroom** (and bedroom_list when applicable) and normally use **user_state** = "decisive" (no extra suggestion question is needed).
          - Only set **household_hint** when the message explicitly mentions family/kids/friends/couple/roommates/etc. (e.g. "family of 4", "we are 3 friends", "just the two of us").
        - **When the user gives BOTH a bedroom count AND family/kids/friends/couple/roommates info in the same message** (e.g. "3 bedrooms, I have 2 children", "we want 3 bedrooms and we are a family of 4", "we need 3 bedrooms we are a family of five"):
          - The bedroom number is the property preference; the family part is context. Do NOT disregard the bedroom and suggest again.
          - Set **bedroom** and **bedroom_list** from the bedroom count (e.g. "3", ["3"]).
          - Set **household_hint** = "family" (or friends/couple) when they mention who will live there.
          - Set **user_state** = "decisive" and **unsure_fields** = [] so the bot stores the bedroom and moves to the next question.
        - **MULTIPLE NUMBERS in one message (CURRENT QUESTION = bedroom):** The user may give messy input with several numbers (e.g. bedroom count + family size, kids count). You MUST identify which number answers "how many bedrooms" and which refers to people/household. Use word order and context:
          - The number that answers the bedroom question is often: the first number in the message, or the number next to "bedroom(s)", or the number after "need/want/looking for X".
          - Numbers that go with "family (of) X", "X children", "X members", "we are X", "family member of X" are PEOPLE/household size — set **household_hint** but do NOT put that number in bedroom.
          - Examples: "3 as i have family member of 2" → bedroom=3 (user is answering 3 bedrooms), 2=family size → **bedroom**="3", **household_hint**="family", **user_state**="decisive". "we are 5 need 3 bedrooms" → bedroom=3, household_hint=family. "4 we are 5 in family" → bedroom=4 (first number answers the question), 5=household. Always extract the bedroom value when you can identify it; do not leave bedroom null just because another number appears with family context.
        - **FORMULA — when to EXTRACT bedroom vs when to SUGGEST:** (1) **Number + household description (by name or count):** If the user gives a bedroom number (e.g. "2", "3 bedrooms") AND describes who will live there (e.g. "wife and me", "only me and my wife", "2 kids", "wife, 2 children and parents"), then the number is their bedroom choice → set **bedroom**, **household_hint** (family/couple/single/friends), **user_state** = "decisive". No suggestion needed. (2) **Household only, no bedroom number, or explicitly "suggest":** If they only describe household (e.g. "I have wife, 2 children and parents — suggest something", "just me and my partner", "we are a couple", "I am bachelor") without giving a bedroom count, or they ask "you suggest" / "what do you recommend" → set **bedroom** = null, **household_hint**, **user_state** = "unsure", **unsure_fields** = ["bedroom"] so the bot suggests. (3) Family/couple/single/friends can be expressed by **name/role**: "wife and me", "me and my husband", "only my wife and me", "2 children and parents", "I have wife 2 children and parents", "I am bachelor", "I will live there alone".
        - When `household_hint = "family"` and CURRENT QUESTION is "bedroom" and `bedroom` is null:
          - If `family_size` is known, use it to suggest a **bedroom range** instead of a fixed number:
            - family_size ≤ 2 → suggest 1–2 bedrooms.
            - family_size = 3 → suggest 2–3 bedrooms.
            - family_size = 4 → suggest 3–4 bedrooms.
            - family_size ≥ 5 → suggest 3–5 bedrooms.
          - Clearly say this is a suggestion and ask which number or range they prefer. Only set bedroom when the user chooses (e.g. "3", "2-3").
        - When `household_hint = "single"` and CURRENT QUESTION is "bedroom":
          - Suggest 1–2 bedrooms (1 if they want something simple, 2 if they want extra space or an office) and ask which they prefer. Do not re-ask a rigid "how many bedrooms?".
        
        9. **CONFIRMING A SUGGESTED RANGE (store for API and move on)**
        - Use CONVERSATION CONTEXT to see what the assistant just suggested (e.g. "3–4 bedrooms usually work well", "2 bedrooms").
        - If the user agrees with that suggestion (e.g. "yes", "sounds right", "that works", "same", "ok same", "no same i guess", "sure", "ok got it"), then:
          - Set **bedroom** to that suggested value (e.g. "3-4" or "2") so it is stored for the API.
          - Set **user_state** = "decisive" and **unsure_fields** = [] so the bot moves to the next question.
        - Do not leave bedroom null when the user clearly agreed; the flow should store the suggestion and ask the next question.
        
        10. **MODIFICATIONS (user changes previous answers)**
        - Sometimes the user will want to change information they already gave, even if we are currently asking about another field. For example:
          - "I want to change the location"
          - "can we change the number of bedrooms?"
          - "let's update the budget a bit"
          - "actually, make it 2 bedrooms instead"
        - Use two generic fields to represent this:
          - `modification_target`: which field they are changing: "area", "bedroom", "budget", "purpose", or null.
          - `modification_type`: "change", "increase", "decrease", or null (when not clear).
        - If the user clearly wants to change a field but **does not yet give the new value**:
          - Set `modification_target` to that field.
          - Leave the corresponding value in `extracted_info` as null.
          - Set `user_state` = "unsure" and include that field in `unsure_fields` so the bot can ask: "what new location do you have in mind?" or similar.
        - If the user both expresses change AND gives the new value in the same message:
          - Set `modification_target` to that field.
          - Fill the new value in `extracted_info` (e.g. `area: "Rio de Janeiro"`, `bedroom: "2"`, `budget: "6M"`).
          - Normally set `user_state` = "decisive" and clear that field from `unsure_fields` so the bot can accept the change and move forward.
        
        11. **TYPOS & INFORMAL WORDING (extract correctly anyway):**
        - Normalize city names: "saou paulo", "sao paolo", "sao paulo" → area "São Paulo". "rio" → "Rio de Janeiro".
        - Bedroom misspellings: "2 bedrom", "3 bedrms", "3 bed" → treat as bedroom count (2, 3, 3).
        - Purpose: "for living", "to live in", "residential", "residencial" → purpose "Residencial". "rental", "for rent out", "investiment", "to rent" → purpose "Investimento".
        - Budget: "1 milion", "half million", "1.5 m", "500k", "max 1 million" → normalize to numeric or "500k"/"1M" style; extract and set decisive.
        
        12. **CHANGE OF MIND IN ONE MESSAGE (take the final / corrected value):**
        - "actually not 3 make it 2 bedrooms" → bedroom "2", modification_target "bedroom", decisive.
        - "Rio no wait São Paulo" → area "São Paulo" (last stated wins).
        - "2 bedrooms no 3" → bedroom "3" (user corrects to 3). "no" or "actually" often introduces the real answer.
        
        13. **NEGATIVES & EXCLUSION:**
        - "not Rio, São Paulo" → area "São Paulo", decisive (exclusion + positive value).
        - "not 2 bedrooms" (no other number) → bedroom null; set needs_clarification or unsure so bot can ask "so how many bedrooms?".
        - "no budget limit" → budget null; needs_clarification or leave for next question.
        
        14. **DISAMBIGUATE BY CURRENT QUESTION (same word, different field):**
        - User says only "3": if CURRENT QUESTION is "bedroom" → bedroom "3"; if CURRENT QUESTION is "budget" → budget "3000000" or "3M" (interpret as 3 million). Always use CURRENT QUESTION to decide which field the number belongs to.
        - User says "São Paulo" while CURRENT QUESTION is "budget" → still extract area "São Paulo" (fill what they gave); bot can then ask for budget.
        
        15. **MODIFICATION FOLLOW-UP ("you suggest" / "same as before"):**
        - When we asked "What new location?" (last_question area) and user says "you suggest" or "give me ideas": leave area null in extracted_info, unsure_fields ["area"] → bot stays on area and shows area suggestions (do not jump to bedroom).
        - When user says "same as before" or "keep São Paulo" after "What new location?" → set area to the previous value from context (e.g. "São Paulo"), user_state decisive, so we save and move on.
        
        CONVERSATION CONTEXT:
        {context}
        
        CURRENTLY COLLECTED:
        - Property Type: {collected_data.get('property_type', 'Not collected')}
        - Area: {collected_data.get('area', 'Not collected')}
        - Bedrooms: {collected_data.get('bedroom', 'Not collected')}
        - Budget: {collected_data.get('budget', 'Not collected')}
        - Purpose: {collected_data.get('purpose', 'Not collected')}
        
        USER MESSAGE: "{message}"
        
        EXTRACTION RULES:
        1. Extract ANY property information mentioned
        2. **CRITICAL**: ALWAYS extract property numbers when mentioned (1-20)
        3. Handle confusing speech patterns intelligently
        4. "2 one" = property 2, "2nd one" = property 2, "#2" = property 2
        5. Ignore phrases like "last search", "first search", "previous results" - just extract the number
        6. For bedrooms, use BOTH bedroom_list and bedroom_range when appropriate
        7. For multiple areas, use BOTH areas (list) and area (primary)
        8. When CURRENT QUESTION is "bedroom" and the message has multiple numbers: the number that answers "how many bedrooms" (often first number, or next to "bedroom") goes in bedroom; numbers with "family of X", "X children", "member of X" are people only → set household_hint, do NOT put in bedroom. Always extract bedroom when identifiable (e.g. "3 as i have family member of 2" → bedroom=3).
        9. **PROPERTY TYPE extraction:** Normalize any mention of property type into the canonical list: "Apartamento", "Casa", "Studio", "Cobertura", "Casa em condomínio", "Residencial", "Comercial", "Villa". Normalization rules: "apartment"/"apto"/"flat" → "Apartamento"; "house"/"home" → "Casa"; "studio"/"kitchenette" → "Studio"; "penthouse"/"cobertura"/"rooftop" → "Cobertura"; "villa"/"chacara"/"chácara" → "Villa"; "gated"/"condominio"/"condominium house" → "Casa em condomínio"; "commercial"/"office" → "Comercial"; "residential complex"/"residencial" → "Residencial". User may mention MULTIPLE types (e.g. "apartment or house", "villa and studio") — collect ALL into **property_type_list** as a list and set **property_type** to the first/primary. If user says "change the property type" or "I want a different type", set modification_target = "property_type".
        10. Normalize typos: city names (saou paulo → São Paulo), bedroom (bedrom, bedrms), purpose (for living → Residencial, rental → Investimento), budget (1 milion, 500k, half million).
        11. Change of mind in one message: take the final/corrected value ("actually not 3 make it 2" → bedroom 2; "Rio no wait São Paulo" → area São Paulo). Same for property type: "apartment no wait villa" → property_type "Villa".
        12. "Same", "same as before", "yes", "ok", "sounds good" after a suggestion: use CONVERSATION CONTEXT to set the field to the value the assistant just suggested; user_state decisive.
        13. Use CURRENT QUESTION to disambiguate: "3" when question is bedroom → bedroom 3; when question is budget → budget 3M.
        14. Number + family/couple/single/friends by name (e.g. "2 will work as i have only wife and me", "just me and my wife 2", "1 is fine for me, I live alone") → bedroom = that number, household_hint = family/couple/single/friends, user_state = decisive. Do not leave bedroom null.
        15. When CURRENT QUESTION is "budget" and the user gives a money range (e.g. "800k to 1.2M", "400k–800k", "up to 1.5M"), fill **budget** only. Do NOT fill bedroom with that range, even if you see numbers.
        
        Respond in JSON format (no comments):
        {{
            "is_relevant": true/false,
        "extracted_info": {{
            "property_type": "Apartamento|Casa|Studio|Cobertura|Casa em condomínio|Residencial|Comercial|Villa|null",
            "property_type_list": ["Apartamento","Villa"] or [],
            "areas": ["São Paulo", "Campinas"] or [],
            "area": "primary extracted location or null",
            "bedroom": "single number or range like '2-3' or null",
            "bedroom_list": ["1","2","3"] or [],
            "budget": "extracted budget value or null",
            "purpose": "Residencial|Investimento|null",
            "property_number": "extracted property number or null",
            "household_hint": "family|friends|couple|single|null (when user mentions who will live there)",
            "family_size": "total number of people in the household as a string (e.g. '2','4') or null when unknown"
        }},
            "user_state": "decisive|unsure|exploring",
            "unsure_fields": ["property_type","area","bedroom","budget","purpose"] or [],
            "modification_target": "property_type|area|bedroom|budget|purpose|null",
            "modification_type": "change|increase|decrease|null",
            "confidence": "high|medium|low",
            "needs_clarification": true/false,
            "clarification_reason": "why clarification needed or null",
            "contains_correction": true/false
        }}
        
        Examples:
        Input: "i like 2 one"
        Output: {{"is_relevant": true, "extracted_info": {{"property_number": "2","areas":[],"area":null,"bedroom":null,"bedroom_list":[]}}, "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false}}
        
        Input: "the 2nd one in the latest search is good"
        Output: {{"is_relevant": true, "extracted_info": {{"property_number": "2","areas":[],"area":null,"bedroom":null,"bedroom_list":[]}}, "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false}}
        
        Input: "I'm looking in São Paulo and Campinas, 2 to 3 bedrooms"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas": ["São Paulo","Campinas"],
            "area": "São Paulo",
            "bedroom": "2-3",
            "bedroom_list": ["2","3"],
            "budget": null,
            "purpose": null,
            "property_number": null
          }},
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "1, 2, or maybe 3 bedrooms"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas": [],
            "area": null,
            "bedroom": "3",
            "bedroom_list": ["1","2","3"],
            "budget": null,
            "purpose": null,
            "property_number": null
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "i love pizza"
        Output: {{"is_relevant": false, "extracted_info": {{}}, "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false}}
        
        Input: "i want to see some properties" or "proeprties" or "peorpeties"
        Output: {{"is_relevant": true, "extracted_info": {{"areas":[],"area":null,"bedroom":null,"bedroom_list":[],"budget":null,"purpose":null,"property_number":null,"household_hint":null}}, "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false}}
        
        Input: "i am not sure i have doubts regarding to this"
        Output: {{"is_relevant": true, "extracted_info": {{"areas":[],"area":null,"bedroom":null,"bedroom_list":[],"budget":null,"purpose":null,"property_number":null,"household_hint":null}}, "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false}}
        
        Input: "we are a family of 5"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":null,
            "bedroom_list":[],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "unsure",
          "unsure_fields": ["bedroom"],
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "i have 4 children you suggest"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":null,
            "bedroom_list":[],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "unsure",
          "unsure_fields": ["bedroom"],
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "i have three children, what do you suggest for bedrooms?"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":null,
            "bedroom_list":[],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "unsure",
          "unsure_fields": ["bedroom"],
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "we are a family of four and we want 3 bedrooms"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"3",
            "bedroom_list":["3"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": null,
          "modification_type": null,
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "3" (user was just asked about bedrooms; CURRENT QUESTION is "bedroom")
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"3",
            "bedroom_list":["3"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": null
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": null,
          "modification_type": null,
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "3 bedrooms, I have 2 children" (CURRENT QUESTION is "bedroom")
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"3",
            "bedroom_list":["3"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": null,
          "modification_type": null,
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "3 as i have family member of 2" (CURRENT QUESTION is "bedroom")
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"3",
            "bedroom_list":["3"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": null,
          "modification_type": null,
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "we need 3 bedrooms we are a family of five" (CURRENT QUESTION is "bedroom")
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"3",
            "bedroom_list":["3"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": null,
          "modification_type": null,
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "maybe 2 or 3 bedrooms, i have two kids" (CURRENT QUESTION is "bedroom")
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"2-3",
            "bedroom_list":["2","3"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": null,
          "modification_type": null,
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "4 we are 5 in family" (CURRENT QUESTION is "bedroom" — first number answers bedroom, second is household size)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"4",
            "bedroom_list":["4"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": "family"
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": null,
          "modification_type": null,
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "I want to change the location"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":null,
            "bedroom_list":[],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": null
          }},
          "user_state": "unsure",
          "unsure_fields": ["area"],
          "modification_target": "area",
          "modification_type": "change",
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": true
        }}
        
        Input: "actually make it 2 bedrooms instead"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"2",
            "bedroom_list":["2"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint": null
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "modification_target": "bedroom",
          "modification_type": "change",
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "i was thinking of 2 what do you think"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"2",
            "bedroom_list":["2"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint":null
          }},
          "user_state": "unsure",
          "unsure_fields": ["bedroom"],
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        Input: "no same i guess"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":"3-4",
            "bedroom_list":["3","4"],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint":"family"
          }},
          "user_state": "decisive",
          "unsure_fields": [],
          "confidence": "high",
          "needs_clarification": false,
          "clarification_reason": null,
          "contains_correction": false
        }}
        
        === TOUGH / WORST-CASE EXAMPLES (extract smoothly even from messy input) ===
        
        Input: "we are 2 adults and 3 kids so maybe 3 or 4 bedrooms" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3-4", "bedroom_list":["3","4"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "2 children 3 bedrooms" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3", "bedroom_list":["3"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "3 or 4 we are family of 5" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3-4", "bedroom_list":["3","4"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "family of 6 need 4 bedrooms" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"4", "bedroom_list":["4"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "5 bedrooms for family of 4" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"5", "bedroom_list":["5"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "actually not 3 make it 2 bedrooms"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"2", "bedroom_list":["2"], "budget":null, "purpose":null, "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": "bedroom", "modification_type": "change",
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": true
        }}
        
        Input: "Rio no wait São Paulo"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":["São Paulo"], "area": "São Paulo", "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": true
        }}
        
        Input: "2 bedrooms no 3" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3", "bedroom_list":["3"], "budget":null, "purpose":null, "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": true
        }}
        
        Input: "saou paulo" (CURRENT QUESTION: area — typo)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":["São Paulo"], "area": "São Paulo", "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "not Rio, São Paulo"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":["São Paulo"], "area": "São Paulo", "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": true
        }}
        
        Input: "2 kids 2 bedrooms 800k"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"2", "bedroom_list":["2"], "budget": "800000", "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "bedroom 3 family 4" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3", "bedroom_list":["3"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "we are 4 need 3 bed" (CURRENT QUESTION: bedroom — typo "bed")
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3", "bedroom_list":["3"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "for living" (CURRENT QUESTION: purpose)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget":null, "purpose": "Residencial", "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "rental" or "for rent out" (CURRENT QUESTION: purpose)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget":null, "purpose": "Investimento", "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "around 500k" (CURRENT QUESTION: budget)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget": "500000", "purpose":null, "property_number":null, "household_hint": null, "family_size": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "3" (CURRENT QUESTION: budget — disambiguate: 3 = 3M)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget": "3000000", "purpose":null, "property_number":null, "household_hint": null, "family_size": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "i think range 800k to 1.2 million" (CURRENT QUESTION: budget)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget": "800000-1200000", "purpose":null, "property_number":null, "household_hint": null, "family_size": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "i have 2 kids so 3 will works or may be lets do 2" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"2", "bedroom_list":["2","3"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": "change",
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": true
        }}
        
        Input: "São Paulo or Campinas, which is better for a family with kids?" (CURRENT QUESTION: area)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":["São Paulo","Campinas"], "area":null, "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": "family" }},
          "user_state": "unsure", "unsure_fields": ["area"], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "Pinheiros, Vila Madalena or Moema – which is better for bachelors, I like nightlife" (CURRENT QUESTION: area)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":["Pinheiros","Vila Madalena","Moema"], "area":null, "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": "single", "family_size": null }},
          "user_state": "unsure", "unsure_fields": ["area"], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "same" (CURRENT QUESTION: bedroom; assistant just suggested "3-4 bedrooms")
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3-4", "bedroom_list":["3","4"], "budget":null, "purpose":null, "property_number":null, "household_hint": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "you suggest" (CURRENT QUESTION: area; we asked "What new location?" — no new value, stay on area)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": null }},
          "user_state": "unsure", "unsure_fields": ["area"], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "i have 2 kids so 3" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"3", "bedroom_list":["3"], "budget":null, "purpose":null, "property_number":null, "household_hint": "family", "family_size": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "2 will works as i ahev only wife and me" (CURRENT QUESTION: bedroom — number + couple by name)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"2", "bedroom_list":["2"], "budget":null, "purpose":null, "property_number":null, "household_hint": "couple", "family_size": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "just me and my wife 2 bedrooms" or "2 for me and my partner" (CURRENT QUESTION: bedroom)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":"2", "bedroom_list":["2"], "budget":null, "purpose":null, "property_number":null, "household_hint": "couple", "family_size": null }},
          "user_state": "decisive", "unsure_fields": [], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "i have wife 2 children and parents suggest something" (CURRENT QUESTION: bedroom — no number, ask for suggestion)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": "family", "family_size": null }},
          "user_state": "unsure", "unsure_fields": ["bedroom"], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "just me and my partner" (CURRENT QUESTION: bedroom — household only, no number)
        Output: {{
          "is_relevant": true,
          "extracted_info": {{ "areas":[], "area":null, "bedroom":null, "bedroom_list":[], "budget":null, "purpose":null, "property_number":null, "household_hint": "couple", "family_size": null }},
          "user_state": "unsure", "unsure_fields": ["bedroom"], "modification_target": null, "modification_type": null,
          "confidence": "high", "needs_clarification": false, "clarification_reason": null, "contains_correction": false
        }}
        
        Input: "i have family of 2 member in total then suggest the number of bedroom please"
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":["São Paulo"],
            "area":"São Paulo",
            "bedroom":null,
            "bedroom_list":[],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint":"family",
            "family_size":"2"
          }},
          "user_state":"unsure",
          "unsure_fields":["bedroom"],
          "modification_target":null,
          "modification_type":null,
          "confidence":"high",
          "needs_clarification":false,
          "clarification_reason":null,
          "contains_correction":false
        }}
        
        Input: "sorry i am bachlor i am the single person living there so now help me find the rooms."
        Output: {{
          "is_relevant": true,
          "extracted_info": {{
            "areas":[],
            "area":null,
            "bedroom":null,
            "bedroom_list":[],
            "budget":null,
            "purpose":null,
            "property_number":null,
            "household_hint":"single",
            "family_size":null
          }},
          "user_state":"unsure",
          "unsure_fields":["bedroom"],
          "modification_target":null,
          "modification_type":null,
          "confidence":"high",
          "needs_clarification":false,
          "clarification_reason":null,
          "contains_correction":false
        }}
        """
        
        return prompt
    
    def _fallback_extraction(self, message: str, session: Dict) -> Dict[str, Any]:
        """Fallback extraction using regex patterns."""
        message_lower = message.lower()
        
        result = {
            "extracted_info": {},
            "contains_correction": False
        }
        
        # Area extraction
        if any(term in message_lower for term in ['são paulo', 'sao paulo', 'sao paulo']):
            result["extracted_info"]["area"] = "São Paulo"
        
        # Bedroom extraction
        bedroom_match = re.search(r'(\d+)\s*(?:bedroom|bed|room|bhk|quarto|dormitório)', message_lower)
        if bedroom_match:
            result["extracted_info"]["bedroom"] = bedroom_match.group(1)
        
        # Budget extraction
        budget_match = re.search(r'(\d+[.,]?\d*)\s*(?:mil|k|m|million)?', message_lower)
        if budget_match:
            result["extracted_info"]["budget"] = budget_match.group(0)
        
        # Purpose extraction
        if any(word in message_lower for word in ['investment', 'investimento', 'alugar', 'rent']):
            result["extracted_info"]["purpose"] = "Investimento"
        elif any(word in message_lower for word in ['residence', 'residencial', 'live', 'home', 'moradia']):
            result["extracted_info"]["purpose"] = "Residencial"
        
        return result
    
    # ==================== VALIDATION METHODS ====================
    async def _validate_budget_with_ranges(self, session: Dict, collected: Dict, llm_analysis: Dict) -> Dict[str, Any]:
        """
        Proceed to property search once required fields are collected.

        NOTE: City-based "minimum market budget" validation has been intentionally removed for now.
        We store what the user provides and always hit the property search API; if it returns results,
        we display them. (You can reintroduce market-range validation later when real data is ready.)
        """
        print(f"💰 VALIDATE BUDGET CALLED:")
        print(f"   Collected: {collected}")
        
        # CRITICAL CHECK: Only validate if ALL fields are properly collected
        if not self._all_fields_collected(collected):
            print(f"   ❌ Skipping validation: Not all fields collected")
            # Go back to asking missing fields
            missing_fields = self._get_missing_fields_in_order(collected)
            if missing_fields:
                return await self._ask_question(session, missing_fields[0])
            else:
                # Shouldn't happen, but fallback
                return await self._search_and_display_properties(session, collected)

        # All required fields collected → always proceed to search (no market-range gate).
        print("   Proceeding to search (market-range validation disabled)")
        return await self._search_and_display_properties(session, collected)
    
    # ==================== CASUAL CONVERSATION HANDLER ====================
    # async def _check_casual_conversation(self, message: str, session: Dict) -> Optional[Dict[str, Any]]:
    #     """Handle casual conversations professionally."""
    #     message_lower = message.lower().strip()
        
    #     casual_topics = {
    #         'greeting': ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening'],
    #         'how_are_you': ['how are you', 'how do you do', 'how is it going'],
    #         'weather': ['weather', 'rain', 'sun', 'hot', 'cold'],
    #         'jokes': ['joke', 'funny', 'haha', 'lol'],
    #         'food': ['pizza', 'food', 'hungry', 'restaurant']
    #     }
        
    #     detected_topic = None
    #     for topic, keywords in casual_topics.items():
    #         if any(keyword in message_lower for keyword in keywords):
    #             detected_topic = topic
    #             break
        
    #     if detected_topic == 'greeting':
    #         # Check if orchestrator already greeted
    #         if len(session.get('history', [])) > 1:
    #             # Go straight to business
    #             missing_fields = self._get_missing_fields_in_order(session['collected_data'])
    #             next_field = missing_fields[0] if missing_fields else None
    #             if next_field:
    #                 return await self._ask_question(session, next_field)
        
    #     if detected_topic:
    #         session['casual_count'] = session.get('casual_count', 0) + 1
            
    #         if detected_topic == 'greeting' and session.get('casual_count', 0) <= 1:
    #             greeting = random.choice(self.personality['responses']['greeting'])
    #             reply = greeting.format(experience=self.personality['experience'], emoji=self.personality['emoji'])
                
    #             # Add first question
    #             missing_fields = self._get_missing_fields_in_order(session['collected_data'])
    #             next_field = missing_fields[0] if missing_fields else None
    #             if next_field:
    #                 config = self.field_configs.get(next_field, {})
    #                 if config.get('question_templates'):
    #                     question = random.choice(config['question_templates']).format(emoji=self.personality['emoji'])
    #                     reply += f"\n\n{question}"
    #                     session['last_question'] = next_field
    #         else:
    #             casual_resp = random.choice(self.personality['responses']['casual_response'])
    #             reply = casual_resp
                
    #             # Redirect to business
    #             missing_fields = self._get_missing_fields_in_order(session['collected_data'])
    #             next_field = missing_fields[0] if missing_fields else None
    #             if next_field:
    #                 redirect = random.choice(self.personality['responses']['redirect'])
    #                 config = self.field_configs.get(next_field, {})
    #                 if config.get('question_templates'):
    #                     question = random.choice(config['question_templates']).format(emoji=self.personality['emoji'])
    #                     reply += f" {redirect.format(question=question)}"
    #                     session['last_question'] = next_field
            
    #         return {
    #             'reply': reply,
    #             'collected_fields': session['collected_data'].copy(),
    #             'search_performed': False,
    #             'properties_found': 0,
    #             'casual_handled': True
    #         }
    async def _check_casual_conversation(self, message: str, session: Dict) -> Optional[Dict[str, Any]]:
        """Handle casual conversations professionally."""
        message_lower = message.lower().strip()
        
        casual_topics = {
            'greeting': ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening'],
            'how_are_you': ['how are you', 'how do you do', 'how is it going'],
            'weather': ['weather', 'rain', 'sun', 'hot', 'cold'],
            'jokes': ['joke', 'funny', 'haha', 'lol'],
            'food': ['pizza', 'food', 'hungry', 'restaurant']
        }
        
        detected_topic = None
        for topic, keywords in casual_topics.items():
            if any(keyword in message_lower for keyword in keywords):
                detected_topic = topic
                break
        
        if detected_topic == 'greeting':
            # For greeting, just go straight to the first question
            missing_fields = self._get_missing_fields_in_order(session['collected_data'])
            next_field = missing_fields[0] if missing_fields else None
            if next_field:
                return await self._ask_question(session, next_field)
        
        # For other casual topics, handle as before
        elif detected_topic:
            session['casual_count'] = session.get('casual_count', 0) + 1
            
            casual_resp = random.choice(self.personality['responses']['casual_response'])
            reply = casual_resp
            
            # Redirect to business
            missing_fields = self._get_missing_fields_in_order(session['collected_data'])
            next_field = missing_fields[0] if missing_fields else None
            if next_field:
                redirect = random.choice(self.personality['responses']['redirect'])
                config = self.field_configs.get(next_field, {})
                if config.get('question_templates'):
                    question = random.choice(config['question_templates']).format(emoji=self.personality['emoji'])
                    reply += f" {redirect.format(question=question)}"
                    session['last_question'] = next_field
            
            return {
                'reply': reply,
                'collected_fields': session['collected_data'].copy(),
                'search_performed': False,
                'properties_found': 0,
                'casual_handled': True
            }
        
        return None
    
    # ==================== FIELD VALIDATION METHODS ====================
    def _validate_area(self, area: str) -> Tuple[bool, str]:
        """Validate area input."""
        if not area:
            return False, "Area is required"
        
        area_lower = area.lower()
        
        # Check if it's a Brazilian city
        brazilian_cities = ['são paulo', 'sao paulo', 'rio de janeiro', 'brasília', 'brasilia',
                           'belo horizonte', 'curitiba', 'porto alegre', 'fortaleza', 'salvador', 'recife']
        
        for city in brazilian_cities:
            if city in area_lower:
                return True, ""
        
        # Could still be a neighborhood, so accept it
        return True, ""
    
    def _validate_bedroom(self, bedroom: str) -> Tuple[bool, str]:
        """Validate bedroom count."""
        if not bedroom:
            return False, "Bedroom count is required"
        
        try:
            # Handle ranges like "2-3"
            if '-' in bedroom:
                parts = bedroom.split('-')
                if len(parts) == 2:
                    min_bed = int(parts[0])
                    max_bed = int(parts[1])
                    if 1 <= min_bed <= 5 and 1 <= max_bed <= 5 and min_bed <= max_bed:
                        return True, ""
            else:
                bed_num = int(bedroom)
                if 1 <= bed_num <= 5:
                    return True, ""
        except:
            pass
        
        return False, "Please enter a valid bedroom count (1-5)"
    
    def _validate_budget(self, budget: str) -> Tuple[bool, str]:
        """Validate budget format."""
        if not budget or budget.lower() == 'not specified':
            return True, ""  # Allow "Not specified"
        
        # Try to parse it
        min_budget, max_budget = self._parse_brazilian_budget(budget)
        if min_budget is not None or max_budget is not None:
            return True, ""
        
        return False, "Please enter a valid budget (e.g., 500k, R$ 500.000, 0.5M)"
    
    def _validate_purpose(self, purpose: str) -> Tuple[bool, str]:
        """Validate purpose."""
        if not purpose:
            return False, "Purpose is required"
        
        purpose_lower = purpose.lower()
        if any(word in purpose_lower for word in ['investment', 'investimento', 'alugar', 'rent']):
            return True, ""
        elif any(word in purpose_lower for word in ['residence', 'residencial', 'live', 'home', 'moradia']):
            return True, ""
        
        return False, "Please specify if this is for residence or investment"

    def _validate_property_type(self, property_type: str) -> Tuple[bool, str]:
        """Validate property type input — accept any non-empty value."""
        if not property_type or str(property_type).strip().lower() in ('null', 'none', ''):
            return False, "Please specify the type of property you are looking for"
        return True, ""

    # ==================== HELPER METHODS (Keep from original) ====================
    def _detect_city_info(self, area: str, session: Dict):
        """Detect Brazilian city from area input."""
        area_lower = area.lower()
        
        for city_key, city_data in self.brazilian_cities.items():
            if city_key in area_lower or city_data['name'].lower() in area_lower:
                session['city_info'] = {
                    'city': city_data['name'],
                    'data': city_data,
                    'detected': True
                }
                print(f"📍 Detected city: {city_data['name']}")
                return
        
        session['city_info'] = {
            'city': 'Brazil (general)',
            'data': None,
            'detected': False
        }
    
    def _parse_brazilian_budget(self, budget_str: str) -> Tuple[Optional[int], Optional[int]]:
        """Parse Brazilian budget formats."""
        if not budget_str or budget_str.lower() == 'not specified':
            return None, None
        
        budget_str = str(budget_str).strip().lower()
        
        # Remove R$ symbol and common words
        budget_str = budget_str.replace('r$', '').replace('reais', '').replace('real', '').strip()
        budget_str = budget_str.replace('budget', '').replace('around', '').replace('about', '').strip()
        
        # Handle Brazilian decimal format
        if ',' in budget_str and '.' in budget_str:
            budget_str = budget_str.replace('.', '').replace(',', '.')
        
        # Handle ranges
        if '-' in budget_str or ' to ' in budget_str or '~' in budget_str:
            separator = '-' if '-' in budget_str else (' to ' if ' to ' in budget_str else '~')
            parts = budget_str.split(separator)
            if len(parts) == 2:
                min_val = self._parse_single_value(parts[0].strip())
                max_val = self._parse_single_value(parts[1].strip())
                if min_val and max_val:
                    return min_val, max_val
                elif max_val:
                    return 0, max_val
        
        # Single value
        single_val = self._parse_single_value(budget_str)
        if single_val:
            return None, single_val
        
        return None, None
    
    def _parse_single_value(self, value_str: str) -> Optional[int]:
        """Parse single monetary value."""
        if not value_str:
            return None
        
        value_str = str(value_str).strip().lower()
        value_str = value_str.replace(',', '').replace(' ', '')
        
        # Handle suffixes
        if value_str.endswith('mil'):
            value_str = value_str[:-3].strip()
            try:
                num = float(value_str.replace('.', '').replace(',', '.'))
                return int(num * 1000)
            except:
                pass
        
        if value_str.endswith('k'):
            value_str = value_str[:-1].strip()
            try:
                num = float(value_str.replace('.', '').replace(',', '.'))
                return int(num * 1000)
            except:
                pass
        
        if value_str.endswith('mi') or 'million' in value_str:
            value_str = value_str.replace('million', '').replace('mi', '').strip()
            try:
                num = float(value_str.replace('.', '').replace(',', '.'))
                return int(num * 1000000)
            except:
                pass
        
        # Handle Brazilian format
        if '.' in value_str and len(value_str.split('.')[-1]) == 3:
            value_str = value_str.replace('.', '')
        
        # Try parsing as number
        try:
            return int(float(value_str.replace(',', '.')))
        except:
            pass
        
        return None
    
    def _get_brazilian_market_range(self, bedrooms: str, city_info: Dict) -> Optional[Dict]:
        """Get market price range for given bedrooms."""
        try:
            if isinstance(bedrooms, str) and '-' in bedrooms:
                bedroom_num = int(bedrooms.split('-')[0])
            else:
                bedroom_num = int(bedrooms)
            
            if bedroom_num < 1 or bedroom_num > 5:
                bedroom_num = 3
            
            city_data = city_info.get('data')
            if city_data and 'price_ranges_per_bhk' in city_data:
                if bedroom_num in city_data['price_ranges_per_bhk']:
                    return city_data['price_ranges_per_bhk'][bedroom_num]
            
            # Fallback ranges
            fallback_ranges = {
                1: {'min': 200000, 'ideal_min': 280000, 'avg': 360000, 'buffer_percentage': 20},
                2: {'min': 320000, 'ideal_min': 440000, 'avg': 560000, 'buffer_percentage': 20},
                3: {'min': 480000, 'ideal_min': 660000, 'avg': 840000, 'buffer_percentage': 20},
                4: {'min': 720000, 'ideal_min': 990000, 'avg': 1260000, 'buffer_percentage': 20},
                5: {'min': 1050000, 'ideal_min': 1440000, 'avg': 1830000, 'buffer_percentage': 20}
            }
            
            return fallback_ranges.get(bedroom_num, fallback_ranges[3])
            
        except:
            return None
    
    def _validate_with_flexible_ranges(self, user_budget: int, market_range: Dict) -> Dict[str, Any]:
        """Validate budget with flexible ranges."""
        min_price = market_range['min']
        ideal_min = market_range['ideal_min']
        buffer_percentage = market_range.get('buffer_percentage', 20)
        
        buffer_zone_min = min_price * (1 - buffer_percentage/100)
        
        if user_budget >= ideal_min:
            return {'is_acceptable': True, 'is_ideal': True}
        elif user_budget >= min_price:
            return {'is_acceptable': True, 'is_ideal': False}
        elif user_budget >= buffer_zone_min:
            return {'is_acceptable': True, 'is_ideal': False}
        else:
            return {'is_acceptable': False, 'is_ideal': False}
    
    async def _suggest_budget_adjustment(self, session: Dict, collected: Dict, 
                                        user_budget: int, market_range: Dict) -> Dict[str, Any]:
        """Suggest budget adjustments professionally."""
        bedrooms = collected.get('bedroom')
        city_info = session.get('city_info', {})
        city_name = city_info.get('city', 'this area')
        
        min_price = market_range['min']
        
        if bedrooms == '1':
            reply = f"I understand you're looking for a 1-bedroom property with a budget of R$ {user_budget:,.0f}. {self.personality['emoji']} In {city_name}, 1-bedroom properties typically start from R$ {min_price:,.0f}. Would you consider increasing your budget to at least R$ {min_price:,.0f}, or shall we look at studio apartments within your current range?"
        elif bedrooms == '2':
            reply = f"For 2-bedroom properties in {city_name}, the market typically starts around R$ {min_price:,.0f}. Your budget of R$ {user_budget:,.0f} is a bit below this range. Would you prefer to increase your budget, or would you like to explore 1-bedroom options that might fit better within your current investment?"
        else:
            try:
                bedroom_num = int(bedrooms.split('-')[0]) if isinstance(bedrooms, str) and '-' in bedrooms else int(bedrooms)
                suggested_bedrooms = max(1, bedroom_num - 1)
                reply = f"Based on current market rates in {city_name}, {bedrooms}-bedroom properties generally start from R$ {min_price:,.0f}. With your budget of R$ {user_budget:,.0f}, you might have better options with {suggested_bedrooms} bedrooms. Would you like to adjust your bedroom preference, or would you prefer to increase your budget?"
            except:
                reply = f"Based on current market rates in {city_name}, properties in this category generally start from R$ {min_price:,.0f}. Your budget of R$ {user_budget:,.0f} is below this range. Would you like to adjust your requirements or increase your budget?"
        
        session['modification_state'] = 'awaiting_modification_choice'
        session['budget_validation'] = {
            'user_budget': user_budget,
            'market_min': min_price,
            'bedrooms': bedrooms
        }
        
        return {
            'reply': reply,
            'collected_fields': collected.copy(),
            'search_performed': False,
            'properties_found': 0
        }
    
    # ==================== PROPERTY SEARCH (Keep from original) ====================
    async def _search_and_display_properties(self, session: Dict, collected: Dict) -> Dict[str, Any]:
        """
        Search and display properties with images.

        Supports multiple locations and multiple bedroom options by issuing several
        API calls (similar to the standalone test.py script) and de-duplicating
        properties across all results.
        """
        try:
            base_payload = {
                "limit": 10,
                "developer_id": "6914b17bbd6424220f8909e9",
            }

            # --- Areas (single + multiple) ---
            areas: List[str] = []
            if collected.get("areas") and isinstance(collected["areas"], list):
                areas.extend([str(a) for a in collected["areas"] if a])
            if collected.get("area"):
                areas.append(str(collected["area"]))
            # Deduplicate while preserving order
            seen = set()
            areas = [a for a in areas if not (a in seen or seen.add(a))]
            if not areas:
                areas = [None]  # no area filter

            # --- Bedrooms (single + list/range) ---
            bedroom_candidates: List[Optional[int]] = []
            # From bedroom_list if present
            raw_list = collected.get("bedroom_list")
            if isinstance(raw_list, list):
                for b in raw_list:
                    try:
                        bedroom_candidates.append(int(str(b)))
                    except Exception:
                        continue
            # From bedroom string (single or range)
            if collected.get("bedroom"):
                try:
                    b_str = str(collected["bedroom"])
                    if "-" in b_str:
                        start = int(b_str.split("-")[0])
                        bedroom_candidates.append(start)
                    else:
                        bedroom_candidates.append(int(b_str))
                except Exception:
                    pass
            # Normalize bedroom candidates: valid range 1–5
            bedroom_candidates = [
                b for b in bedroom_candidates if isinstance(b, int) and 1 <= b <= 5
            ]
            if not bedroom_candidates:
                bedroom_candidates = [None]  # no bedroom filter
            else:
                # sort & dedupe
                bedroom_candidates = sorted(set(bedroom_candidates))

            # --- Property types (single + list) ---
            prop_type_candidates: List[Optional[str]] = []
            raw_pt_list = collected.get("property_type_list")
            if isinstance(raw_pt_list, list) and raw_pt_list:
                prop_type_candidates.extend([str(t).strip() for t in raw_pt_list if t])
            if collected.get("property_type"):
                prop_type_candidates.append(str(collected["property_type"]).strip())
            # Deduplicate while preserving order
            seen_pt: set = set()
            prop_type_candidates = [t for t in prop_type_candidates if not (t in seen_pt or seen_pt.add(t))]
            if not prop_type_candidates:
                prop_type_candidates = [None]  # no property_type filter

            # --- Budget (maxBudget only, as before) ---
            max_budget_val: Optional[int] = None
            if collected.get("budget") and str(collected.get("budget", "")).lower() != "not specified":
                min_budget, max_budget = self._parse_brazilian_budget(collected["budget"])
                if max_budget is not None:
                    max_budget_val = max_budget
                elif min_budget is not None:
                    max_budget_val = int(min_budget * 1.5)

            # Aggregate all unique properties across queries
            aggregated: Dict[str, Dict] = {}
            last_payload_used: Dict[str, Any] = {}

            for area in areas:
                # Map area -> locality/ location string
                locality = None
                if area:
                    area_lower = area.lower()
                    detected_city = None
                    for city_key in self.brazilian_cities:
                        if (
                            city_key in area_lower
                            or self.brazilian_cities[city_key]["name"].lower() in area_lower
                        ):
                            detected_city = self.brazilian_cities[city_key]["name"]
                            break
                    locality = detected_city or area

                for bedroom in bedroom_candidates:
                  for prop_type in prop_type_candidates:
                    payload = dict(base_payload)
                    if locality:
                        payload["locality"] = locality
                    if bedroom is not None:
                        payload["bedrooms"] = bedroom
                    if max_budget_val is not None:
                        payload["maxBudget"] = max_budget_val
                    if prop_type is not None:
                        payload["propertyType"] = prop_type

                    payload_clean = {k: v for k, v in payload.items() if v is not None}
                    last_payload_used = payload_clean

                    print(f"🔍 Sending to API: {json.dumps(payload_clean, indent=2)}")

                    response = requests.post(
                        self.search_api_url,
                        headers=self.search_api_headers,
                        json=payload_clean,
                        timeout=15,
                    )

                    if response.status_code != 200:
                        # Log but continue trying other combinations
                        print(
                            f"⚠️ Property API error for payload {payload_clean}: "
                            f"{response.status_code} {response.text[:200]}"
                        )
                        continue

                    data = response.json()
                    if isinstance(data, dict):
                        props = data.get("data", [])
                    elif isinstance(data, list):
                        props = data
                    else:
                        props = []

                    for prop in props:
                        pid = prop.get("_id") or prop.get("id")
                        if pid:
                            aggregated[pid] = prop

            properties = list(aggregated.values())
            total = len(properties)

            # Store in session
            session["search_results"] = properties
            session["search_total"] = total
            session["search_offset"] = 0

            if properties:
                # ✨ Ask user how they want to view properties instead of showing all
                return await self._ask_display_preferences(session, collected, total)
            else:
                # No properties found
                used = last_payload_used or {}
                reply = (
                    f"{self.personality['emoji']} **No properties found with your current criteria.**\n\n"
                )
                reply += f"**Search Parameters Used (last combination):**\n"
                for key, value in used.items():
                    reply += f"- {key}: {value}\n"

                reply += f"\n**Here are some suggestions:**\n"
                reply += "1. **Try broadening your search area**\n"
                reply += "2. **Adjust your budget range**\n"
                reply += "3. **Consider different property types**\n"
                reply += "4. **Remove some filters** to see more options\n\n"
                reply += "Would you like to modify your search criteria?"

                return {
                    "reply": reply,
                    "collected_fields": collected.copy(),
                    "search_performed": True,
                    "properties_found": 0,
                    "search_criteria": used,
                }
                
        except requests.exceptions.Timeout:
            reply = f"The property search is taking longer than expected. {self.personality['emoji']}\n\n"
            reply += "This sometimes happens with real-time property databases.\n\n"
            reply += "Would you like to:\n"
            reply += "1. **Try the search again**\n"
            reply += "2. **Schedule a consultation**\n"
            reply += "3. **Browse pre-selected properties**"
            
            return {
                'reply': reply,
                'collected_fields': collected.copy(),
                'search_performed': False,
                'properties_found': 0,
                'error': 'Request timeout'
            }
            
        except Exception as e:
            print(f"❌ EXCEPTION during property search: {str(e)}")
            
            reply = f"I encountered an unexpected issue. {self.personality['emoji']}\n\n"
            reply += "**Error details:** Technical issue accessing property database\n\n"
            reply += "Based on my experience, I'd recommend:\n"
            reply += "1. **Schedule a consultation** with a local specialist\n"
            reply += "2. **Visit our website** for current listings\n"
            reply += "3. **Contact our office** for immediate assistance\n\n"
            reply += "Would you like me to arrange a consultation?"
            
            return {
                'reply': reply,
                'collected_fields': collected.copy(),
                'search_performed': False,
                'properties_found': 0,
                'error': str(e)
            }
    
    def _format_properties_with_images(self, properties: list) -> str:
        """Format properties as rich cards with image, price range, specs, features and link."""
        if not properties:
            return "No properties found at the moment."

        def _fmt_price(val):
            if val is None:
                return None
            try:
                v = float(val)
                if v >= 1_000_000:
                    return f"R$ {v:,.2f}"
                elif v >= 1_000:
                    return f"R$ {v:,.2f}"
                else:
                    return f"R$ {v:.2f}"
            except (TypeError, ValueError):
                return f"R$ {val}"

        formatted_list = []
        for prop in properties:
            name = prop.get('name', prop.get('title', 'Property'))

            # ── Location ──────────────────────────────────────────────────────────
            address = prop.get('address', prop.get('location', {}))
            if isinstance(address, dict):
                street   = (address.get('street') or '').strip()
                area_name = (address.get('area') or '').strip()
                city     = (address.get('city') or '').strip()
                parts    = [p for p in [street, area_name, city] if p]
                location = ", ".join(parts) if parts else "Location not specified"
            else:
                location = str(address) if address else "Location not specified"

            # ── Price ─────────────────────────────────────────────────────────────
            min_p = prop.get('min_price')
            max_p = prop.get('max_price')
            flat_price = prop.get('price')
            if min_p is not None or max_p is not None:
                lo = _fmt_price(min_p)
                hi = _fmt_price(max_p)
                if lo and hi and lo != hi:
                    price_str = f"{lo} – {hi}"
                else:
                    price_str = hi or lo or "Price on request"
            elif flat_price is not None:
                price_str = _fmt_price(flat_price) or "Price on request"
            else:
                price_str = "Price on request"

            # ── Area ─────────────────────────────────────────────────────────────
            min_a = prop.get('min_area')
            max_a = prop.get('max_area')
            flat_area = prop.get('area', prop.get('size'))
            if min_a is not None or max_a is not None:
                lo_a = f"{float(min_a):.2f}" if min_a is not None else None
                hi_a = f"{float(max_a):.2f}" if max_a is not None else None
                if lo_a and hi_a and lo_a != hi_a:
                    area_str = f"{lo_a}–{hi_a} m²"
                else:
                    area_str = f"{hi_a or lo_a} m²"
            elif flat_area is not None and flat_area != 'N/A':
                area_str = f"{flat_area} m²" if isinstance(flat_area, (int, float)) else str(flat_area)
            else:
                area_str = None

            # ── Status ────────────────────────────────────────────────────────────
            status = prop.get('status', '')

            # ── Features / Amenities ──────────────────────────────────────────────
            features = prop.get('features', [])
            if not isinstance(features, list):
                features = []

            # ── Image ─────────────────────────────────────────────────────────────
            image_url = None
            default_img = prop.get('default_image')
            if isinstance(default_img, dict):
                image_url = (
                    default_img.get('520x280')
                    or default_img.get('800x600')
                    or next(iter(default_img.values()), None)
                )
            elif isinstance(default_img, str) and default_img:
                image_url = default_img
            if not image_url:
                images = prop.get('images', [])
                if isinstance(images, list) and images:
                    img = images[0]
                    image_url = (img.get('url') or img.get('src') if isinstance(img, dict) else img)
                elif prop.get('image'):
                    image_url = prop['image']

            # ── Property detail link ──────────────────────────────────────────────
            original_url  = prop.get('original_property_url', '')
            property_slug = prop.get('property_url', '')
            if original_url:
                detail_url = original_url
            elif property_slug:
                detail_url = f"https://laik.com.br/empreendimento/{property_slug}"
            else:
                detail_url = None

            # ── Bedroom / Parking / Bathroom display strings ──────────────────────
            bed_lo  = prop.get('min_bedrooms')
            bed_hi  = prop.get('max_bedrooms')
            park_lo = prop.get('min_parking')
            park_hi = prop.get('max_parking')
            bath_lo = prop.get('min_bathrooms')
            bath_hi = prop.get('max_bathrooms')

            bed_display  = (f"{bed_lo}–{bed_hi}"   if bed_lo  != bed_hi  else str(bed_hi))   if (bed_lo  is not None and bed_hi  is not None) else (str(bed_hi  or bed_lo)  if (bed_lo  is not None or bed_hi  is not None) else "N/A")
            park_display = (f"{park_lo}–{park_hi}"  if park_lo != park_hi else str(park_hi))  if (park_lo is not None and park_hi is not None) else (str(park_hi or park_lo) if (park_lo is not None or park_hi is not None) else "0")
            bath_display = (f"{bath_lo}–{bath_hi}"  if bath_lo != bath_hi else str(bath_hi))  if (bath_lo is not None and bath_hi is not None) else (str(bath_hi or bath_lo) if (bath_lo is not None or bath_hi is not None) else "N/A")

            # ── Build card ────────────────────────────────────────────────────────
            entry = ""

            if image_url:
                entry += f"![{name}]({image_url})\n\n"

            entry += f"**{name}**\n\n"
            entry += f"📍 {location}\n"
            entry += f"💰 {price_str}\n"
            entry += f"🛏️ {bed_display} Bedrooms | 🚗 {park_display} Parking | 🚿 {bath_display} Bathrooms\n"

            if area_str:
                entry += f"📐 Area: {area_str}\n"

            if status:
                entry += f"🏗️ Status: {status}\n"

            if features:
                feat_str = ", ".join(str(f) for f in features[:12])
                if len(features) > 12:
                    feat_str += "..."
                entry += f"⭐ Amenities: {feat_str}\n"

            if detail_url:
                entry += f"\n🔗 [View details]({detail_url})\n"

            entry += "\n---\n"
            formatted_list.append(entry)

        return "\n".join(formatted_list)

    # ─────────────────────────────────────────────────────────────────────────
    # POST-DISPLAY CHOICE: liked a property  /  refine  /  see more
    # ─────────────────────────────────────────────────────────────────────────

    async def _detect_post_display_intent(self, message: str) -> str:
        """
        Focused LLM classifier: what does the user mean after seeing properties?
        Returns: 'liked_property' | 'refine_search' | 'show_more' | 'unclear'
        """
        try:
            system_prompt = (
                "You are classifying a single user message that was sent AFTER they saw property listings.\n\n"
                "The bot had just asked:\n"
                "\"Do you like any of the properties? Or would you like to refine your search "
                "with more criteria such as bathrooms, parking spots, area, and amenities?\"\n\n"
                "Classify the user reply into EXACTLY ONE of:\n"
                "- \"liked_property\": user liked / is interested in one or more properties, "
                "wants to visit, book, schedule, or references a specific property\n"
                "- \"refine_search\": user wants to add more search filters — bathrooms, parking, "
                "area, amenities, pool, gym, size, features, etc.\n"
                "- \"show_more\": user wants to see more / different properties without adding criteria\n"
                "- \"unclear\": ambiguous (bare \"yes\", \"maybe\", off-topic)\n\n"
                "Rules:\n"
                "• Bare \"yes\" with no other context → \"unclear\"\n"
                "• \"yes, refine\" / \"add amenities\" / \"I need a pool\" → \"refine_search\"\n"
                "• \"yes I like the first one\" / \"I'd like to visit\" / property number/name → \"liked_property\"\n"
                "• \"show more\" / \"next\" / \"see more properties\" → \"show_more\"\n\n"
                "Respond ONLY with valid JSON: {\"intent\": \"<value>\"}"
            )
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f'User message: "{message}"'}
                ],
                temperature=0,
                max_tokens=30
            )
            import json as _json
            data = _json.loads(response.choices[0].message.content.strip())
            intent = data.get("intent", "unclear")
            print(f"🎯 Post-display intent detected: {intent}")
            return intent
        except Exception as e:
            print(f"❌ _detect_post_display_intent error: {e}")
            return "unclear"

    async def _handle_property_choice(self, session: Dict, collected: Dict, message: str) -> Dict[str, Any]:
        """
        Handle the user's response after property cards are shown.
        Routes to: visit scheduling  |  refinement questions  |  more properties  |  clarification
        """
        intent = await self._detect_post_display_intent(message)

        # ── User liked a property → booking ──────────────────────────────────
        if intent == 'liked_property':
            session['awaiting_property_choice'] = False
            return await self._start_visit_scheduling(session)

        # ── User wants to add more criteria → try to extract from THIS message first ──
        if intent == 'refine_search':
            session['awaiting_property_choice'] = False

            # Attempt extraction immediately — user may have given criteria in the same message
            criteria = await self._extract_refinement_criteria(message)
            has_criteria = any([
                criteria.get('bathrooms'),
                criteria.get('parking') is not None and criteria.get('parking') != 0,
                criteria.get('min_area'),
                criteria.get('amenities')
            ])

            if has_criteria:
                # Criteria found in same message — filter and show results right away
                session['extended_state'] = None
                return await self._handle_extended_criteria(session, collected, message)

            # Nothing extractable yet — ask the open-ended follow-up
            session['extended_state'] = 'collecting'
            reply = (
                f"Of course! {self.personality['emoji']} Tell me what else you'd love to have "
                f"in your ideal property — a pool, extra bathrooms, parking spots, "
                f"a gym, minimum size, garden, anything at all. "
                f"Just describe it naturally and I'll find the best match for you!"
            )
            return {
                'reply': reply,
                'collected_fields': collected.copy(),
                'search_performed': True,
                'properties_found': session.get('search_total', 0)
            }

        # ── User wants more properties → next page ───────────────────────────
        if intent == 'show_more':
            session['awaiting_property_choice'] = False
            return await self._handle_show_more_properties(session, collected)

        # ── Unclear — ask for clarification ──────────────────────────────────
        reply = (
            f"I want to help you in the right direction! {self.personality['emoji']}\n\n"
            "Are you **interested in visiting** one of these properties, "
            "or would you like to **add more search criteria** "
            "such as bathrooms, parking, or area size?"
        )
        return {
            'reply': reply,
            'collected_fields': collected.copy(),
            'search_performed': True,
            'properties_found': session.get('search_total', 0)
        }

    # Portuguese amenity keywords that map to English labels used by the LLM
    _AMENITY_MAP = {
        "pool":        ["piscina"],
        "gym":         ["academia"],
        "garden":      ["jardim"],
        "playground":  ["playground", "brinquedoteca"],
        "security":    ["segurança", "portaria", "seguranca"],
        "elevator":    ["elevador"],
        "balcony":     ["varanda", "sacada"],
        "coworking":   ["coworking"],
        "party room":  ["salão de festas", "salao de festas"],
        "barbecue":    ["churrasqueira"],
        "pet area":    ["pet place", "pet care"],
        "sauna":       ["sauna"],
        "tennis":      ["tênis", "tenis", "quadra de tênis"],
        "sports court":["quadra"],
        "cinema":      ["cinema"],
        "spa":         ["spa", "espaço zen", "espaco zen"],
        "gourmet":     ["espaço gourmet", "espaco gourmet", "gourmet"],
        "bike storage":["bicicletário", "bicicletario"],
        "delivery":    ["delivery", "market", "mercado"],
    }

    async def _extract_refinement_criteria(self, message: str) -> dict:
        """
        Extract refinement criteria from ANY free-form user input, no matter how messy.
        Returns: {bathrooms, parking, min_area, amenities: []}
        """
        try:
            system_prompt = """You extract property search refinement criteria from a user message.
The user may write in any style — messy, abbreviated, mixed language, informal.

Return ONLY valid JSON with exactly these keys:
{
  "bathrooms": <integer minimum, or null if not mentioned>,
  "parking": <integer minimum, or null if not mentioned>,
  "min_area": <integer m², or null if not mentioned>,
  "amenities": [<list of English labels, or []>]
}

Extraction rules:
- "at least 2", "minimum 2", "2+", "2 or more" → use 2
- Numbers alone near a feature word → use that number
- Ignore vague words like "big", "nice", "modern" — only extract concrete filters
- For amenities use ONLY these labels (pick closest match):
  pool, gym, garden, playground, security, elevator, balcony, coworking,
  party room, barbecue, pet area, sauna, tennis, sports court, cinema, spa,
  gourmet, bike storage, delivery
- Portuguese words: piscina→pool, academia→gym, churrasqueira→barbecue,
  portaria/segurança→security, elevador→elevator, varanda→balcony,
  quadra→sports court, espaço zen→spa, bicicletário→bike storage
- If a criterion is not mentioned at all → null or []

Examples:
"need 2 baths n a pool" → {"bathrooms":2,"parking":null,"min_area":null,"amenities":["pool"]}
"gym n parking" → {"bathrooms":null,"parking":1,"min_area":null,"amenities":["gym"]}
"80 metros with security n pool" → {"bathrooms":null,"parking":null,"min_area":80,"amenities":["security","pool"]}
"i want piscina, 2 banheiros, vaga pra 2 carros" → {"bathrooms":2,"parking":2,"min_area":null,"amenities":["pool"]}
"something spacious at least 100m gym balcony" → {"bathrooms":null,"parking":null,"min_area":100,"amenities":["gym","balcony"]}"""

            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f'User message: "{message}"'}
                ],
                temperature=0,
                max_tokens=150
            )
            import json as _json
            raw = response.choices[0].message.content.strip()
            # Strip markdown code fences if model wraps output
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            data = _json.loads(raw)
            print(f"🔍 Refinement criteria extracted: {data}")
            return data
        except Exception as e:
            print(f"❌ _extract_refinement_criteria error: {e}")
            return {"bathrooms": None, "parking": None, "min_area": None, "amenities": []}

    def _filter_properties_in_memory(self, properties: list, criteria: dict) -> list:
        """
        Filter an already-fetched property list using the refinement criteria.
        Never calls the API — works purely on session['search_results'].
        """
        filtered = properties

        # ── Bathrooms ─────────────────────────────────────────────────────────
        if criteria.get('bathrooms'):
            min_bath = int(criteria['bathrooms'])
            filtered = [
                p for p in filtered
                if (p.get('max_bathrooms') or 0) >= min_bath
                or (p.get('min_bathrooms') or 0) >= min_bath
            ]
            print(f"🚿 After bathrooms≥{min_bath}: {len(filtered)} properties")

        # ── Parking ───────────────────────────────────────────────────────────
        if criteria.get('parking') is not None:
            min_park = int(criteria['parking'])
            if min_park > 0:
                filtered = [
                    p for p in filtered
                    if (p.get('max_parking') or 0) >= min_park
                    or (p.get('min_parking') or 0) >= min_park
                ]
                print(f"🚗 After parking≥{min_park}: {len(filtered)} properties")

        # ── Minimum area ──────────────────────────────────────────────────────
        if criteria.get('min_area'):
            min_m2 = float(criteria['min_area'])
            filtered = [
                p for p in filtered
                if (p.get('max_area') or 0) >= min_m2
                or (p.get('min_area') or 0) >= min_m2
            ]
            print(f"📐 After min_area≥{min_m2}m²: {len(filtered)} properties")

        # ── Amenities (fuzzy Portuguese match) ────────────────────────────────
        amenities = criteria.get('amenities') or []
        for amenity_label in amenities:
            pt_keywords = self._AMENITY_MAP.get(amenity_label.lower(), [amenity_label.lower()])
            before = len(filtered)
            filtered = [
                p for p in filtered
                if any(
                    kw in " ".join(p.get('features') or []).lower()
                    for kw in pt_keywords
                )
            ]
            print(f"⭐ After amenity '{amenity_label}': {len(filtered)} (was {before})")

        return filtered

    async def _handle_extended_criteria(self, session: Dict, collected: Dict, message: str) -> Dict[str, Any]:
        """
        Handle the user's free-text refinement response.
        Extracts criteria → filters existing session results in memory → shows narrowed list.
        No new API call is made.
        """
        criteria = await self._extract_refinement_criteria(message)

        # Merge into collected_data for display/context
        if criteria.get('bathrooms'):
            collected['bathrooms'] = criteria['bathrooms']
        if criteria.get('parking') is not None:
            collected['parking'] = criteria['parking']
        if criteria.get('min_area'):
            collected['min_area'] = criteria['min_area']
        if criteria.get('amenities'):
            collected['amenities'] = criteria['amenities']
        session['collected_data'] = collected
        session['extended_state'] = None

        # Build acknowledgement of what was understood
        parts = []
        if criteria.get('bathrooms'):
            parts.append(f"{criteria['bathrooms']}+ bathroom(s)")
        if criteria.get('parking') is not None and criteria['parking']:
            parts.append(f"{criteria['parking']}+ parking spot(s)")
        if criteria.get('min_area'):
            parts.append(f"at least {criteria['min_area']} m²")
        if criteria.get('amenities'):
            parts.append(", ".join(criteria['amenities']))

        if not any([criteria.get('bathrooms'), criteria.get('parking'),
                    criteria.get('min_area'), criteria.get('amenities')]):
            # Nothing extracted — ask again gently
            session['extended_state'] = 'collecting'
            return {
                'reply': (
                    f"I didn't quite catch what you're looking for! {self.personality['emoji']}\n\n"
                    "Feel free to describe it any way you like — for example:\n"
                    "_\"I need a pool, 2 bathrooms and at least 70m²\"_"
                ),
                'collected_fields': collected.copy(),
                'search_performed': True,
                'properties_found': session.get('search_total', 0)
            }

        ack = (
            f"Got it! {self.personality['emoji']} Narrowing down to properties with "
            f"**{' · '.join(parts)}** from your current results...\n\n"
        )

        # Filter the already-fetched results — no API call
        original_results = session.get('search_results', [])
        filtered = self._filter_properties_in_memory(original_results, criteria)

        if not filtered:
            # No match after filtering — offer to relax criteria
            session['awaiting_property_choice'] = True
            return {
                'reply': (
                    f"{ack}"
                    f"Unfortunately none of the {len(original_results)} properties match all those criteria. {self.personality['emoji']}\n\n"
                    "Would you like to relax one of the filters, or shall I show the original results again?"
                ),
                'collected_fields': collected.copy(),
                'search_performed': True,
                'properties_found': 0
            }

        # Update session with filtered subset
        session['search_results'] = filtered
        session['search_total'] = len(filtered)
        session['search_offset'] = 0
        session['awaiting_property_choice'] = False

        # Show first 5 of the filtered results
        to_show = filtered[:5]
        formatted = self._format_properties_with_images(to_show)
        session['search_offset'] = len(to_show)

        reply = ack + formatted + "\n"
        if len(filtered) > 5:
            reply += f"Showing **1–5** of **{len(filtered)}** filtered properties.\n\n"
            suggested_replies = ['▶ Next']
        else:
            reply += f"📱 **All {len(filtered)} filtered properties displayed.**\n\n"
            suggested_replies = []

        reply += "Do you like any of the properties? 🏡\n\n"
        reply += "Or would you like to refine further?"
        session['awaiting_property_choice'] = True

        return {
            'reply': reply,
            'collected_fields': collected.copy(),
            'search_performed': True,
            'properties_found': len(filtered),
            'properties': to_show,
            'suggested_replies': suggested_replies
        }

    async def _handle_show_more_properties(self, session: Dict, collected: Dict) -> Dict[str, Any]:
        """Handle pagination — show next batch of 5 properties."""
        try:
            if 'search_results' not in session or not session['search_results']:
                print("❌ No search results found, performing new search")
                return await self._search_and_display_properties(session, collected)
            
            properties = session.get('search_results', [])
            current_offset = session.get('search_offset', 0)
            total = session.get('search_total', 0)
            
            print(f"📊 Showing more properties: offset={current_offset}, total={total}, available={len(properties)}")
            
            # next_offset is current_offset (already advanced by previous page)
            next_offset = current_offset if current_offset > 0 else 5
            
            print(f"📊 Next offset calculated: {next_offset}")
            
            # Check if we have more properties to show
            if next_offset >= len(properties):
                print(f"⚠️ No more properties to show: {next_offset} >= {len(properties)}")
                session['awaiting_property_choice'] = True
                reply = (
                    f"📱 **All {total} properties displayed.**\n\n"
                    "Do you like any of the properties? 🏡\n\n"
                    "Or would you like to refine your search with more criteria "
                    "such as bathrooms, parking spots, area, and amenities?"
                )
                return {
                    'reply': reply,
                    'collected_fields': collected.copy(),
                    'search_performed': True,
                    'properties_found': total
                }
            
            # Get next batch of 5 properties
            next_properties = properties[next_offset:next_offset + 5]
            new_offset = next_offset + len(next_properties)
            
            # Update session offset
            session['search_offset'] = new_offset
            
            # Format properties
            formatted = self._format_properties_with_images(next_properties)
            
            start_num = next_offset + 1
            end_num   = next_offset + len(next_properties)
            
            reply = f"{formatted}"
            
            # Build pagination buttons / end message
            suggested_replies = ['◀ Back']
            remaining = len(properties) - new_offset
            if remaining > 0:
                reply += f"\nShowing **{start_num}–{end_num}** of **{total}** properties."
                suggested_replies.append('▶ Next')
            else:
                # Last page — ask the two key questions and wait for user choice
                reply += f"\n📱 **All {total} properties displayed.**\n\n"
                reply += "Do you like any of the properties? 🏡\n\n"
                reply += "Or would you like to refine your search with more criteria such as bathrooms, parking spots, area, and amenities?"
                session['awaiting_property_choice'] = True
                suggested_replies = ['◀ Back']   # only navigation button; choice is free-text

            return {
                'reply': reply,
                'collected_fields': collected.copy(),
                'search_performed': True,
                'properties_found': total,
                'properties': next_properties,
                'suggested_replies': suggested_replies
            }
            
        except Exception as e:
            print(f"❌ ERROR in show more properties: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Simple fallback - show properties from beginning
            if 'search_results' in session and session['search_results']:
                properties = session['search_results'][:5]
                formatted = self._format_properties_with_images(properties)
                
                reply = f"{formatted}"
                
                return {
                    'reply': reply,
                    'collected_fields': collected.copy(),
                    'search_performed': True,
                    'properties_found': len(session['search_results']),
                    'properties': properties,
                    'suggested_replies': ['▶ Next']
                }
            
            # Complete fallback
            return {
                'reply': f"I had trouble showing more properties. {self.personality['emoji']}\n\n"
                        f"Would you like me to search for properties again?",
                'collected_fields': collected.copy(),
                'search_performed': False,
                'properties_found': 0
            }
    
    async def _handle_show_prev_properties(self, session: Dict, collected: Dict) -> Dict[str, Any]:
        """Handle Back button — show the previous batch of 5 properties."""
        try:
            if 'search_results' not in session or not session['search_results']:
                return await self._search_and_display_properties(session, collected)

            properties = session.get('search_results', [])
            current_offset = session.get('search_offset', 0)
            total = session.get('search_total', 0)

            # current_offset points to the END of what was last shown.
            # Go back two pages of 5 to reach the start of the previous page.
            prev_offset = max(0, current_offset - 10)
            prev_properties = properties[prev_offset:prev_offset + 5]
            session['search_offset'] = prev_offset + len(prev_properties)

            formatted = self._format_properties_with_images(prev_properties)

            start_num = prev_offset + 1
            end_num   = prev_offset + len(prev_properties)

            reply = f"{formatted}"
            reply += f"\nShowing **{start_num}–{end_num}** of **{total}** properties."

            suggested_replies = []
            if prev_offset > 0:
                suggested_replies.append('◀ Back')
            suggested_replies.append('▶ Next')

            return {
                'reply': reply,
                'collected_fields': collected.copy(),
                'search_performed': True,
                'properties_found': total,
                'properties': prev_properties,
                'suggested_replies': suggested_replies
            }

        except Exception as e:
            print(f"❌ ERROR in show prev properties: {str(e)}")
            return {
                'reply': f"I had trouble going back. {self.personality['emoji']} Would you like me to show the properties from the beginning?",
                'collected_fields': collected.copy(),
                'search_performed': False,
                'properties_found': 0
            }

    async def _handle_modification_flow(self, session: Dict, collected: Dict, llm_analysis: Dict) -> Dict[str, Any]:
        """Handle budget/bedroom modifications."""
        # Simplified modification flow
        extracted_info = llm_analysis.get('extracted_info', {})
        modification_state = session.get('modification_state')
        
        if modification_state == 'awaiting_modification_choice':
            # User needs to choose: increase budget or reduce bedrooms
            if extracted_info.get('budget'):
                collected['budget'] = extracted_info['budget']
                session['modification_state'] = None
                return await self._validate_budget_with_ranges(session, collected, llm_analysis)
            elif extracted_info.get('bedroom'):
                collected['bedroom'] = extracted_info['bedroom']
                session['modification_state'] = None
                return await self._validate_budget_with_ranges(session, collected, llm_analysis)
            else:
                reply = f"I want to make sure I understand correctly. {self.personality['emoji']} Would you like to adjust your budget, or would you prefer to look at properties with different bedroom counts?"
        else:
            # Default response
            reply = f"Based on your preferences, would you like to adjust your budget or consider properties with fewer bedrooms? {self.personality['emoji']}"
        
        return {
            'reply': reply,
            'collected_fields': collected.copy(),
            'search_performed': False,
            'properties_found': 0
        }
    
    def _get_conversation_context(self, session: Dict) -> str:
        """Get conversation context."""
        history = session.get('history', [])
        if len(history) < 2:
            return "Beginning of conversation."
        
        recent = history[-6:]
        context_lines = []
        for msg in recent:
            role = "User" if msg.get('role') == 'user' else "Aira"
            content = msg.get('content', '')[:100]
            context_lines.append(f"{role}: {content}")
        
        return "\n".join(context_lines)














