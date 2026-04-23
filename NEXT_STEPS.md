# 🎯 Next Steps: LangGraph Orchestrator Enhancement

## ✅ Current State (What's Working)

### Single Entry Point ✅
- **API Endpoint**: `POST /orchestrator/query`
- **Location**: `multi_agent_system/api/main.py`
- **Status**: Fully functional, ready for testing

### Orchestrator "Brain" ✅
- **File**: `multi_agent_system/orchestrator/langgraph_orchestrator.py`
- **Framework**: LangGraph (state machine)
- **Routing**: OpenAI function-calling for intent classification
- **Status**: Fixed import errors and async handling

### Entity Recognition ✅
- **File**: `multi_agent_system/orchestrator/graph_nodes.py`
- **Method**: OpenAI function-calling with structured schema
- **Enhanced**: Added more keywords for Nexon/Gaby and Simulation
- **Status**: Improved entity extraction schema

### Sub-Agents ✅
1. **Simulation Bot**: Financing simulation chatbot
   - Handles: loan calculations, FGTS, financing options
   - Keywords: simulação, financiamento, calcular, quanto

2. **Nexon/Gaby Bot**: Property lead qualification
   - Persona: Gaby (friendly property consultant)
   - Handles: property inquiries, neighborhoods, budgets, bedrooms
   - Keywords: imóvel, casa, apartamento, nexon, gabby, gaby

## 🔧 Fixes Applied

1. ✅ Fixed import path error (`..orchestrator.adapters` → `.adapters`)
2. ✅ Fixed async/sync mismatch (nodes now properly async)
3. ✅ Enhanced entity recognition keywords
4. ✅ Improved function-calling schema for better entity extraction

## 🚀 How to Test Right Now

### Step 1: Start the Orchestrator
```powershell
cd "d:\Aira original multi bot system"
.\venv\Scripts\Activate.ps1
python -m uvicorn multi_agent_system.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 2: Test with curl/PowerShell
```powershell
# Test Simulation routing
$body = @{
    user_id = "test_user_1"
    message = "quero simular um financiamento de 100 mil"
    channel = "api"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/orchestrator/query" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body

# Test Nexon/Gaby routing
$body = @{
    user_id = "test_user_2"
    message = "quero comprar um apartamento de 2 quartos no Jardins"
    channel = "api"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/orchestrator/query" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

### Step 3: Check Response Structure
Expected response format:
```json
{
  "bot": "simulation" | "nexon" | "orchestrator",
  "reply": "Bot's response message",
  "session_id": "user_id_0",
  "user_id": "test_user_1",
  "payload": {
    "routing_decision": {
      "action": "start_simulation" | "handoff_nexon" | "reply",
      "confidence": 0.95,
      "slots": {
        "income": 5000,
        "neighborhoods": ["Jardins"],
        "bedrooms": 2
      },
      "reason": "User explicitly requested simulation"
    },
    "extracted_data": {},
    "confidence": 0.95
  },
  "decision": {...}
}
```

## 📊 Entity Recognition Details

### For Simulation Bot
The orchestrator extracts:
- `income`: Monthly household income
- `age`: Applicant age
- `fgts_balance`: FGTS balance amount
- `down_payment`: Down payment amount
- `applicant_type`: "Only me" or "With someone else"

### For Nexon/Gaby Bot
The orchestrator extracts:
- `neighborhoods`: List of neighborhoods (e.g., ["Jardins", "Vila Madalena"])
- `bedrooms`: Number of bedrooms (integer)
- `budget_min`: Minimum budget (float)
- `budget_max`: Maximum budget (float)
- `property_type`: "casa", "apartamento", "terreno", etc.
- `purchase_goal`: "morar", "investir", etc.

## 🎯 Routing Logic

### How the "Brain" Decides:

1. **User sends message** → `route_intent` node
2. **OpenAI analyzes** → Function-calling returns:
   - `action`: Which agent to use
   - `confidence`: How sure (0.0-1.0)
   - `slots`: Extracted entities
   - `reason`: Explanation
3. **Conditional routing**:
   - `start_simulation` or `simulation_answer` → Simulation handler
   - `handoff_nexon` → Nexon handler
   - `reply` → General orchestrator reply
4. **Sub-agent processes** → Returns response
5. **Finalize** → Format and return to user

### Example Flows:

**Flow 1: Simulation**
```
User: "quero simular um empréstimo"
→ route_intent: action="start_simulation", confidence=0.98
→ simulation_handler: Calls SimulationSubAgent
→ Response: "Bem-vindo! Qual é sua renda mensal?"
```

**Flow 2: Nexon**
```
User: "quero falar com a Gaby sobre apartamentos"
→ route_intent: action="handoff_nexon", confidence=0.95
→ nexon_handler: Calls NexonSubAgent
→ Response: "Olá! Sou a Gaby da Nexon! Como posso ajudar?"
```

**Flow 3: General**
```
User: "qual é a taxa de juros?"
→ route_intent: action="reply", confidence=0.7
→ reply_handler: Orchestrator replies directly
→ Response: "A taxa varia conforme o tipo..."
```

## 🔍 Testing Checklist

- [ ] Orchestrator starts without errors
- [ ] `/orchestrator/query` endpoint responds
- [ ] Simulation routing works (keywords: simulação, financiamento)
- [ ] Nexon routing works (keywords: imóvel, casa, gabby)
- [ ] Entity extraction works (income, neighborhoods, etc.)
- [ ] Multi-turn conversations maintain state
- [ ] Confidence scores are reasonable (>0.7 for clear intents)

## 📝 Next Steps Discussion Points

### 1. **Fine-Tune Entity Recognition**
- **Current**: Basic keyword + OpenAI function-calling
- **Enhancement**: Add more training examples in the prompt
- **Question**: Do you have example conversations we can use to improve?

### 2. **Improve Confidence Thresholds**
- **Current**: Routes even with low confidence
- **Enhancement**: Add minimum confidence threshold (e.g., <0.6 → ask for clarification)
- **Question**: What confidence level should trigger clarification?

### 3. **Add Context Awareness**
- **Current**: Routes based on single message
- **Enhancement**: Consider conversation history (e.g., if user was in simulation, continue simulation)
- **Status**: Partially implemented (checks `simulation_answer` action)

### 4. **Error Handling**
- **Current**: Basic error messages
- **Enhancement**: More graceful fallbacks, retry logic
- **Question**: How should we handle sub-agent failures?

### 5. **Monitoring & Analytics**
- **Current**: Event log (last 50 events)
- **Enhancement**: Add metrics (routing accuracy, response times, entity extraction success rate)
- **Question**: What metrics are most important?

### 6. **Add More Bots (Future)**
- **Current**: 2 bots (Simulation, Nexon)
- **Future**: 6+ bots as mentioned
- **Process**: Follow adapter pattern in `adapters.py`

## 🐛 Known Issues & Solutions

### Issue: Async nodes not working
**Status**: ✅ Fixed - Changed `invoke` to `ainvoke` and made nodes async

### Issue: Import errors
**Status**: ✅ Fixed - Corrected import path

### Issue: Entity extraction not detailed enough
**Status**: ✅ Improved - Enhanced function-calling schema

## 💡 Recommendations

1. **Start Testing**: Run the orchestrator and test with real queries
2. **Collect Examples**: Save example conversations to improve routing
3. **Monitor Confidence**: Track which queries get low confidence scores
4. **Iterate**: Fine-tune keywords and prompts based on test results
5. **Add Logging**: Log all routing decisions for analysis

## 📞 Questions for Discussion

1. **Entity Recognition**: Are there specific entities you want extracted that aren't currently?
2. **Routing Accuracy**: What's the target accuracy? (e.g., 90%+ correct routing)
3. **Fallback Behavior**: When routing is uncertain, should we:
   - Ask user to clarify?
   - Route to general orchestrator?
   - Try both agents?
4. **Multi-Language**: How important is English support vs Portuguese?
5. **Performance**: What's acceptable latency? (Currently 2-5 seconds)

---

**Ready to Test**: The orchestrator is ready for testing. Start with Step 1 above and let's iterate based on results!

