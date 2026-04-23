# AiraOrchestrator - Multi-Agent System Setup & Run Guide

## Overview

The Aira multi-agent system is built on **LangGraph** with a unified orchestrator that intelligently routes user messages to specialized sub-agents (Simulation, Nexon/Gabby) or handles general queries. The orchestrator uses OpenAI function-calling for structured intent detection with Portuguese/English language support.

### Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Orchestrator (port 8000)             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │         AiraOrchestrator (LangGraph State Machine)       │  │
│  │                                                          │  │
│  │  START → route_intent ──┬──→ simulation_handler         │  │
│  │                         │→ nexon_handler               │  │
│  │                         └──→ reply_handler → finalize   │  │
│  │                                             ↓            │  │
│  │                                            END           │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ├─ Simulation Sub-Agent (local adapter)                       │
│  ├─ Nexon/Gabby Sub-Agent (local adapter)                     │
│  └─ OpenAI LLM (intent routing + general replies)              │
│                                                                 │
│  ├─ /orchestrator/query (API endpoint)                         │
│  ├─ /webhooks/whatsapp (WhatsApp integration)                  │
│  └─ /health, /diagnostics/events (monitoring)                 │
└─────────────────────────────────────────────────────────────────┘
```

## Prerequisites

- Python 3.13+ with venv
- OpenAI API key (for gpt-4o-mini or gpt-3.5-turbo)
- Optional: WhatsApp Business API credentials (for production)

## Installation & Setup

### 1. Navigate to workspace root
```powershell
cd "d:\Aira original multi bot system"
```

### 2. Create/activate virtual environment (if not already done)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies
```powershell
pip install -r requirements.txt
```

All required packages are pre-listed:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation
- `langchain` - LLM orchestration
- `langgraph` - Agentic AI with state machines
- `openai` - OpenAI API client
- `python-dotenv` - Environment variable management
- `httpx` - Async HTTP client

### 4. Configure environment

Edit or create `multi_agent_system/.env`:

```env
# OpenAI Configuration (REQUIRED)
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o-mini  # or gpt-3.5-turbo

# Orchestrator Settings
ORCHESTRATOR_PORT=8000
ORCHESTRATOR_HOST=0.0.0.0

# Sub-Agent Ports
SIMULATION_AGENT_PORT=8001
ABYARA_AGENT_PORT=8002

# WhatsApp Integration (Optional)
ENABLE_WHATSAPP=false
WHATSAPP_VERIFY_TOKEN=your_verify_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_id
WHATSAPP_ACCESS_TOKEN=your_access_token
WHATSAPP_API_BASE_URL=https://graph.instagram.com/v18.0

# Como CRM Integration (Optional)
ENABLE_COMO_CRM=false
COMO_API_BASE_URL=https://api.comocrm.com
COMO_API_KEY=your_crm_key
```

**IMPORTANT**: The `.env` file is loaded from `multi_agent_system/` root (not workspace root). All agents and orchestrator read from this centralized location.

## Running the System

### Option 1: Run Only the Orchestrator (Recommended for Testing)

The orchestrator wraps and calls sub-agents locally (no separate processes needed).

```powershell
# Terminal 1: Start orchestrator
python -m uvicorn multi_agent_system.api.main:app --host 0.0.0.0 --port 8000 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Option 2: Interactive CLI Chat Client

Open a new terminal and run the CLI client:

```powershell
# Terminal 2: Start interactive CLI client (connects to running orchestrator)
python -m multi_agent_system.orchestrator.cli_client
```

This opens an interactive chat where you can:
- Type messages in Portuguese or English
- See routing decisions and confidence scores
- View extracted entities
- Monitor multi-turn conversation state

**Example interactions:**
```
You: quero simular um empréstimo
🤖 SIMULATION: Bem-vindo ao simulador! Qual valor deseja simular?
📊 Routing Decision:
   Action: start_simulation
   Confidence: 95.0%

You: 10000 reais
🤖 SIMULATION: Simulando empréstimo de R$10.000...

You: fale com Nexon
🤖 ABYARA: Olá! Sou Nexon. Como posso ajudá-lo?
📊 Routing Decision:
   Action: handoff_nexon
   Confidence: 98.0%

You: qual a taxa de juros?
🤖 GENERAL: A taxa de juros varia conforme o tipo de empréstimo...
```

**CLI Commands:**
- `history` - Show full conversation history
- `clear` - Clear history
- `verbose` - Toggle detailed routing info
- `quit` or `exit` - Exit chat

### Option 3: Run Demo Mode

Runs a pre-scripted conversation to demonstrate routing:

```powershell
python -m multi_agent_system.orchestrator.cli_client demo
```

### Option 4: API Testing with curl/Postman

While orchestrator is running:

```powershell
# Test API endpoint directly
curl -X POST http://localhost:8000/orchestrator/query `
  -H "Content-Type: application/json" `
  -d @'{\"user_id\":\"test_user\",\"message\":\"quero simular\",\"channel\":\"api\"}'

# Health check
curl http://localhost:8000/health

# View recent events
curl http://localhost:8000/diagnostics/events
```

Expected response:
```json
{
  "bot": "simulation",
  "reply": "Bem-vindo ao simulador! Qual valor deseja simular?",
  "payload": {
    "routing_decision": {
      "action": "start_simulation",
      "confidence": 0.95,
      "extracted_slots": {"loan_type": "geral"},
      "reasoning": "User explicitly asked to simulate a loan"
    }
  },
  "decision": {...}
}
```

## Project Structure

```
multi_agent_system/
├── orchestrator/                          # Main orchestrator package
│   ├── __init__.py
│   ├── graph_state.py                     # Pydantic state schema (OrchestratorState)
│   ├── graph_nodes.py                     # LangGraph node functions (route_intent)
│   ├── langgraph_orchestrator.py          # Main orchestrator class (AiraOrchestrator)
│   ├── cli_client.py                      # Interactive CLI test client (NEW)
│   ├── adapters.py                        # Sub-agent wrappers (unchanged)
│   ├── main_agent.py                      # Old MasterOrchestrator (deprecated)
│   ├── router.py                          # Old router (deprecated)
│   ├── state.py                           # Old state (deprecated)
│   └── validation.py                      # Old validation (deprecated)
│
├── agents/
│   ├── simulation_agent/                  # Financing simulation chatbot
│   │   ├── main_enhanced.py               # Entry point
│   │   ├── simulation_engine.py           # Core logic (unchanged)
│   │   ├── financial_advisor.py           # LLM interface (unchanged)
│   │   └── api/main.py                    # Simulation API (port 8001)
│   │
│   └── nexon_lead_agent/                 # Lead qualification agent
│       ├── main.py                        # Entry point
│       ├── llm_service.py                 # LLM interface (unchanged)
│       ├── qualification_engine.py        # Core logic (unchanged)
│       └── local_chat.py                  # Local chat interface (unchanged)
│
├── api/
│   └── main.py                            # FastAPI orchestrator endpoint (UPDATED)
│
├── shared/
│   ├── settings.py                        # Global configuration loader
│   └── clients/                           # WhatsApp, Como CRM adapters
│
└── .env                                   # Environment variables (CENTRALIZED)
```

## Key Implementation Details

### 1. **OrchestratorState** (graph_state.py)
Pydantic model tracking:
- Conversation messages (list of `{role, content}`)
- Routing decisions (`{action, confidence, extracted_slots, reasoning}`)
- Agent-specific data (simulation_session_id, nexon_phone_number, etc.)
- Workflow state (current_handler, extracted_data, conversation_summary)

### 2. **Intent Routing** (graph_nodes.py)
Uses OpenAI function-calling to classify user intent:
- **Actions**: `start_simulation`, `simulation_answer`, `handoff_nexon`, `reply`
- **Confidence**: 0.0-1.0 (used for quality monitoring)
- **Extracted Slots**: Entities like `{loan_type, amount, purpose}` (Portuguese/English NER)
- **Fallback**: Keyword-based routing if OpenAI fails

Supported keywords:
```
Portuguese: simula, empréstimo, financiar, nexon, gabby, consultor, taxa, juros
English: simulate, loan, finance, nexon, gabby, consultant, rate, interest
```

### 3. **AiraOrchestrator** (langgraph_orchestrator.py)
Main orchestrator class:
- Builds StateGraph with 5 nodes: `route_intent`, `simulation_handler`, `nexon_handler`, `reply_handler`, `finalize`
- Conditional routing edges based on routing decision action
- Per-session state management (`self.sessions` dict keyed by `user_id`)
- Async `handle_message(user_id, message, session_id)` method
- Returns structured response: `{bot, reply, payload{routing_decision, ...}}`

### 4. **Sub-Agent Adapters** (adapters.py)
Wraps sub-agents without modifying internals:
- `SimulationSubAgent.process_message(message)` → calls simulation agent
- `NexonSubAgent.process_message(message)` → calls Nexon agent
- Both are synchronous but called via `asyncio.to_thread()` in LangGraph

## Troubleshooting

### Issue: "OpenAI API Key not found"
**Solution**: Ensure `OPENAI_API_KEY` is set in `multi_agent_system/.env`
```powershell
# Verify key is loaded
python -c "from multi_agent_system.shared import get_settings; print(get_settings().openai_api_key[:20]+'...')"
```

### Issue: "Cannot connect to http://localhost:8000"
**Solution**: Start the orchestrator first (Terminal 1)
```powershell
python -m uvicorn multi_agent_system.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Issue: Sub-agent import errors
**Solution**: All agents use relative imports. Ensure running from workspace root with venv activated.
```powershell
cd "d:\Aira original multi bot system"
.\venv\Scripts\Activate.ps1
```

### Issue: "LangGraph not installed"
**Solution**: Reinstall dependencies
```powershell
pip install -r requirements.txt --force-reinstall
```

### Issue: CLI client hangs on input
**Solution**: If running in IDE (VSCode), use integrated terminal. For PowerShell, ensure Python interactive mode works:
```powershell
python -c "print(input('test: '))"
```

## Testing Checklist

- [ ] Orchestrator starts on port 8000
- [ ] Health endpoint responds: `curl http://localhost:8000/health`
- [ ] CLI client connects and responds to messages
- [ ] Routing confidence > 80% for clear intents
- [ ] Multi-turn conversation maintains state
- [ ] Portuguese keywords recognized
- [ ] English keywords recognized (fallback)
- [ ] WhatsApp webhook returns 200 (if enabled)
- [ ] CRM sync works (if enabled)

## Performance & Scaling Notes

### Current Setup
- **Latency**: ~2-5 seconds per message (OpenAI function-calling + sub-agent processing)
- **Concurrency**: Async/await throughout; can handle ~100+ concurrent users
- **Memory**: ~200MB base + ~5MB per active session

### Future Scaling to 6-7 Bots
The LangGraph architecture enables:
1. Add new sub-agents as `SimulationSubAgent`-like adapters in `orchestrator/adapters.py`
2. Extend `route_intent()` function to recognize new domains
3. Add new graph nodes for each agent handler
4. Add new state fields in `OrchestratorState` for agent-specific data
5. Scale horizontally with multiple orchestrator instances (session affinity needed)

## FAQ

**Q: Can I run sub-agents separately (not as local adapters)?**
A: Yes, but would require HTTP calls instead of in-process. Current setup is simpler and faster. To change, modify `SimulationSubAgent.process_message()` to call HTTP instead.

**Q: How do I add a new bot?**
A: 
1. Create adapter class in `orchestrator/adapters.py`
2. Add handler node in `langgraph_orchestrator.py`
3. Update `route_intent()` in `graph_nodes.py` to recognize new intent
4. Add new state fields in `graph_state.py` if needed

**Q: How do I change the LLM model?**
A: Update `OPENAI_MODEL` in `.env` or edit model strings in code:
- `graph_nodes.py`: `model="gpt-3.5-turbo"` → `model="gpt-4o"`
- `langgraph_orchestrator.py`: Similar changes

**Q: Can I use local LLM instead of OpenAI?**
A: Yes, via LangChain adapters. Would need to update `graph_nodes.py` to use `ChatOllama` or similar instead of `ChatOpenAI`.

**Q: How do I persist conversation history?**
A: Sessions are in-memory (`self.sessions` dict). To persist:
1. Add database (e.g., PostgreSQL + SQLAlchemy)
2. Save/load state in `handle_message()` before/after graph execution
3. LangGraph Checkpointer can handle this with `SQLiteSaver` or similar

## Support & Debugging

Enable debug logging:
```powershell
# Set environment variable
$env:OPENAI_LOG=debug
python -m uvicorn multi_agent_system.api.main:app --reload
```

View event log:
```powershell
curl http://localhost:8000/diagnostics/events | ConvertFrom-Json | Format-Table
```

## Next Steps

1. **Start orchestrator** → see "Running the System" above
2. **Test with CLI client** → validate routing and responses
3. **Enable WhatsApp** → update `.env` with credentials
4. **Add more bots** → extend architecture as described in "Future Scaling"
5. **Deploy to production** → use Docker, cloud platform (see separate deployment guide)

---

**Last Updated**: 2024
**Orchestrator Version**: LangGraph 1.0.4
**Framework**: FastAPI + LangChain + LangGraph
