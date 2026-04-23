# AIRA Streamlit App — Blueprint & Recreation Guide

> Use this document to recreate `streamlit_app.py` from scratch.  
> Hand this file to an AI agent and say: *"Recreate the Streamlit app exactly as described in this blueprint."*

---

## 1. What This App Is

A **single-page chat UI** built with Streamlit that connects a user to the AIRA multi-agent real estate assistant system.

- The user types messages in a chat input field at the bottom.
- The bot (AIRA) replies with markdown-formatted text including property cards, images, prices, amenities, etc.
- After property results are shown, **clickable Next / Back buttons** appear below the chat so the user can page through results without typing.
- The whole thing runs with: `streamlit run streamlit_app.py`

---

## 2. File Location

```
d:\laik-multi-bot-system\streamlit_app.py
```

---

## 3. Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | UI framework |
| `python-dotenv` | Load `.env` file |
| `nest_asyncio` | Allow async inside Streamlit's running event loop |

All already installed in the project venv.

---

## 4. Backend Connection

The Streamlit app does **not** call any HTTP endpoint. It imports and calls the orchestrator **directly in-process**:

```python
from multi_agent_system.orchestrator.simple_orchestrator import SimpleOrchestrator
from multi_agent_system.orchestrator.adapters import (
    NexonAdapter,
    PropertyConsultantAdapter,
    SimulationAdapter,
)
```

The orchestrator is initialised **once** and cached with `@st.cache_resource` so it survives reruns without reinitialising:

```python
@st.cache_resource
def _get_orchestrator():
    orch = SimpleOrchestrator(api_key)
    orch.register_agent("simulation", SimulationAdapter())
    orch.register_agent("nexon", NexonAdapter())
    orch.register_agent("property", PropertyConsultantAdapter())
    return orch
```

The orchestrator is called with:

```python
result = await orch.process_message(user_id, message, session_id)
```

Because Streamlit is synchronous but the orchestrator is async, a helper `_run_async(coro)` wraps every call:

```python
def _run_async(coro):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import nest_asyncio
            nest_asyncio.apply()
            return loop.run_until_complete(coro)
        return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)
```

---

## 5. Environment Variables

The app looks for `.env` in these locations (first found wins):

1. `./` (project root)
2. `./multi_agent_system/`
3. Same directory as `streamlit_app.py`
4. `multi_agent_system/` relative to script

Required variable: `OPENAI_API_KEY`

---

## 6. Session State Keys

| Key | Type | Purpose |
|---|---|---|
| `messages` | `list[dict]` | Full chat history. Each item: `{"role": "user"\|"assistant", "content": str}` |
| `session_id` | `str \| None` | Session ID returned by the orchestrator, passed back on every call |
| `user_id` | `str` | Fixed as `"streamlit_user"` |
| `suggested_replies` | `list[str]` | Button labels from last bot response (e.g. `["◀ Back", "▶ Next"]`) |
| `pending_action` | `str \| None` | Stores a button label when clicked; processed at the start of the next Streamlit run |

---

## 7. Orchestrator Response Contract

The orchestrator returns a dict. The app uses these fields:

| Field | Type | Used for |
|---|---|---|
| `reply` | `str` | Bot message text (supports full Markdown including images) |
| `session_id` | `str` | Persisted for next call |
| `suggestedReplies` | `list[str]` | Rendered as clickable buttons below the chat |

---

## 8. Render / Execution Flow (Every Streamlit Run)

```
START OF RUN
│
├─ 1. PENDING BUTTON ACTION CHECK
│     If st.session_state.pending_action is set:
│       - Clear it immediately (prevents infinite loop)
│       - Call _process_input(orch, action)
│         → appends user msg + bot reply to messages
│         → updates session_id and suggested_replies
│
├─ 2. RENDER CHAT HISTORY
│     Loop st.session_state.messages
│     Render each as st.chat_message("user") or st.chat_message("assistant")
│     Content rendered with st.markdown() (supports images, bold, links)
│
├─ 3. RENDER PAGINATION BUTTONS
│     If st.session_state.suggested_replies is non-empty:
│       Create N equal columns (one per button label)
│       For each label render st.button(label, use_container_width=True)
│       On click:
│         - Set st.session_state.pending_action = label
│         - Clear st.session_state.suggested_replies
│         - Call st.rerun()  ← triggers a new Streamlit run from the top
│
├─ 4. CHAT INPUT (bottom of page)
│     prompt = st.chat_input("Message AIRA…")
│     If prompt is empty → return (nothing happens)
│     If prompt provided:
│       - Call _process_input(orch, prompt)
│       - Call st.rerun()  ← re-renders with updated messages + fresh buttons
│
END OF RUN
```

---

## 9. The `_process_input` Function

This is the single function that handles **both** typed messages and button clicks:

```python
def _process_input(orch, user_input: str) -> None:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.spinner("..."):
        result = _call_orchestrator(orch, user_input)

    st.session_state.session_id = result.get("session_id")
    reply = result.get("reply") or "Sorry — I couldn't generate a reply."
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.suggested_replies = result.get("suggestedReplies", [])
```

Key points:
- Appends the **user message first** so the spinner appears in the right place
- `suggestedReplies` from the result is stored immediately — the buttons appear on the next render pass

---

## 10. Pagination Buttons — How They Work End-to-End

```
Bot returns suggestedReplies: ["▶ Next"]
        ↓
Streamlit renders  [ ▶ Next ]  button
        ↓
User clicks it
        ↓
pending_action = "▶ Next"
suggested_replies = []
st.rerun()
        ↓
Next Streamlit run starts
pending_action detected → _process_input(orch, "▶ Next")
        ↓
property_consultant.py process_message() sees "▶ Next" in exact-match list
→ calls _handle_show_more_properties()
→ returns next 5 properties + new suggestedReplies
        ↓
New buttons rendered: ["◀ Back", "▶ Next"]  (or just ["◀ Back"] on last page)
```

The text triggers in `process_message` that map to pagination (so typing also works):

| Typed text | Action |
|---|---|
| `"▶ Next"`, `"next"`, `"more"`, `"show more"`, `"more properties"`, etc. | Show next 5 properties |
| `"◀ Back"`, `"back"`, `"previous"`, `"prev"`, etc. | Show previous 5 properties |

---

## 11. Page Config

```python
st.set_page_config(page_title="AIRA", layout="centered")
st.title("AIRA")
```

- Layout is `centered` (not wide)
- Title shown at the top of the page

---

## 12. Greeting Message

The initial message pre-loaded into chat history on first load:

```
"Hi! I'm Aira, your real estate consultant. How can I help you today?"
```

Role: `"assistant"`

---

## 13. Full File Structure (annotated)

```
streamlit_app.py
│
├── _load_env()               # finds and loads .env from known paths
├── _ensure_repo_root_on_path() # adds project root to sys.path so imports work
├── _run_async(coro)          # bridges async orchestrator with sync Streamlit
├── _get_orchestrator()       # @st.cache_resource — init once, reuse forever
├── _call_orchestrator(...)   # thin wrapper: calls orch.process_message()
├── _process_input(orch, msg) # handles both typed input and button clicks
│                               appends user+bot messages, updates session state
└── main()
    ├── set_page_config + title
    ├── get orchestrator
    ├── init session state keys
    ├── handle pending_action (button click from previous run)
    ├── render chat history
    ├── render suggested reply buttons
    └── render chat_input + handle typed prompt
```

---

## 14. Important Behaviour Notes

- **`st.rerun()` is called after every input** (typed or button) to force a clean re-render. Without this, buttons would not refresh and messages would not show in the proper chat bubble style.
- **`pending_action` is cleared before processing** to prevent infinite rerun loops if something throws an error mid-processing.
- **`suggested_replies` is cleared** when a button is clicked so the buttons disappear while the spinner is showing, preventing double-clicks.
- **`@st.cache_resource`** on the orchestrator means all agents (including the `PropertyConsultantBot` and its sessions) stay alive in memory across user interactions.
- The orchestrator uses `user_id = "streamlit_user"` and tracks its own session internally via `session_id`.
