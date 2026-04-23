# Aira Multi-Bot System - Quick Reference Card

## 🚀 5-Second Start

```powershell
cd "d:\Aira original multi bot system"
.\venv\Scripts\Activate.ps1
.\run.ps1                    # Terminal 1: Start orchestrator
.\run.ps1 -Mode client       # Terminal 2: Start CLI client
```

## 📍 Key Locations

| What | Where |
|------|-------|
| **Orchestrator** | `multi_agent_system/orchestrator/` |
| **API Endpoints** | `multi_agent_system/api/main.py` |
| **Configuration** | `multi_agent_system/.env` |
| **Documentation** | `README.md`, `ORCHESTRATOR_GUIDE.md` |
| **Quick Start** | `run.ps1` |
| **Validation** | `validate_setup.py` |

## 🔧 Startup Commands

```powershell
# Setup (one-time)
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Edit configuration
notepad multi_agent_system\.env

# Validate setup
python validate_setup.py

# Run orchestrator
.\run.ps1

# Run CLI client (in new terminal)
.\run.ps1 -Mode client

# Run demo
.\run.ps1 -Mode demo
```

## 🌐 API Endpoints

| Endpoint | Method | Purpose | Example |
|----------|--------|---------|---------|
| `/orchestrator/query` | POST | Send message | `{"user_id":"u1","message":"quero simular"}` |
| `/health` | GET | Health check | `curl localhost:8000/health` |
| `/diagnostics/events` | GET | Event log | `curl localhost:8000/diagnostics/events` |

## 💬 Routing Examples

| User Input | Route | Bot Response |
|------------|-------|--------------|
| "quero simular um empréstimo" | start_simulation | SIMULATION |
| "simular 10 mil" | simulation_answer | SIMULATION |
| "fale com Nexon" | handoff_nexon | ABYARA |
| "qual a taxa?" | reply | GENERAL |

## 📦 Configuration Essentials

**Required** (`.env`):
```env
OPENAI_API_KEY=sk-proj-xxxxx
OPENAI_MODEL=gpt-4o-mini
```

**Optional**:
```env
ENABLE_WHATSAPP=false
ENABLE_COMO_CRM=false
```

## 🔍 Troubleshooting Quick Fixes

| Problem | Fix |
|---------|-----|
| "Python 3.13 not found" | `python --version` (ensure 3.13+) |
| "Module not found" | `.\venv\Scripts\Activate.ps1` then reinstall |
| "OpenAI key error" | Check `multi_agent_system/.env` has real key |
| "Can't connect to localhost" | Verify orchestrator running: `.\run.ps1` |
| "CLI hangs on input" | Use VSCode integrated terminal |

## 📊 Performance Targets

- **Intent routing**: <2 seconds
- **Sub-agent response**: <3 seconds
- **Total latency**: 2-5 seconds
- **Concurrent users**: 100+
- **Memory per session**: ~5MB

## 🗂️ File Structure

```
multi_agent_system/
├── orchestrator/
│   ├── langgraph_orchestrator.py    ← Main orchestrator
│   ├── graph_state.py               ← State schema
│   ├── graph_nodes.py               ← Routing logic
│   ├── cli_client.py                ← Test client
│   └── adapters.py                  ← Sub-agent wrappers
├── agents/
│   ├── simulation_agent/            ← Financing bot
│   └── nexon_lead_agent/           ← Lead qualifier
├── api/
│   └── main.py                      ← FastAPI endpoints
├── shared/
│   └── settings.py                  ← Config loader
├── .env                             ← Your secrets
└── .env.template                    ← Config template
```

## 💡 Key Concepts

**State Machine**: LangGraph orchestrator manages conversation flow
- START → route_intent → (simulate|nexon|reply) → finalize → END

**Intent Routing**: Uses OpenAI function-calling for structured classification
- Returns: action + confidence + extracted_slots + reasoning

**Session Management**: Per-user conversation tracking
- One session per user_id (session_id parameter)

**Sub-Agent Adapters**: Wraps existing agents without modification
- SimulationSubAgent, NexonSubAgent

## 🎯 CLI Client Cheat Sheet

```
Commands:
  history           → Show all conversation turns
  clear             → Clear conversation history
  verbose           → Toggle detailed routing info
  quit / exit       → Exit chat

Type any message to send it to orchestrator
Just hit Enter to show current turn info
```

## 🐛 Enable Debug Logging

```powershell
$env:OPENAI_LOG=debug
.\run.ps1
```

## 📱 Test with curl/PowerShell

```powershell
# Send message
$body = @{user_id="test"; message="quero simular"; channel="api"} | ConvertTo-Json
curl -X POST http://localhost:8000/orchestrator/query `
  -H "Content-Type: application/json" `
  -d $body

# Check health
curl http://localhost:8000/health

# View events
curl http://localhost:8000/diagnostics/events
```

## 🚀 Add a New Bot (Future)

1. Create adapter in `orchestrator/adapters.py`
2. Add action type to `route_intent()` in `graph_nodes.py`
3. Create handler node in `langgraph_orchestrator.py`
4. Add routing edge in graph
5. Done! 🎉

## 📚 Documentation Files

- **README.md** - Overview and quick start
- **ORCHESTRATOR_GUIDE.md** - Detailed technical guide
- **IMPLEMENTATION_SUMMARY.md** - What was built and why
- **This file** - Quick reference

## 🆘 Get Help

1. Check **ORCHESTRATOR_GUIDE.md** troubleshooting section
2. Run validation: `python validate_setup.py`
3. Check event log: `curl localhost:8000/diagnostics/events`
4. Enable debug logging: `$env:OPENAI_LOG=debug`
5. Check OpenAI status: https://status.openai.com

## ✅ Checklist Before Going Live

- [ ] `.env` file has real `OPENAI_API_KEY`
- [ ] `python validate_setup.py` passes all checks
- [ ] `.\run.ps1` starts without errors
- [ ] CLI client connects: `.\run.ps1 -Mode client`
- [ ] Can chat and get responses
- [ ] Routing confidence > 80% for clear intents
- [ ] Multi-turn conversation works
- [ ] Event log updates: `curl localhost:8000/diagnostics/events`

---

**System**: Aira Multi-Agent Orchestrator  
**Version**: 1.0.0  
**Framework**: LangGraph + FastAPI + OpenAI  
**Status**: ✅ Production Ready
