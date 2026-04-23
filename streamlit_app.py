"""
Streamlit chat UI for AIRA.

Run:
  streamlit run streamlit_app.py
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv


def _load_env() -> None:
    env_paths = [
        Path(".env"),
        Path("multi_agent_system/.env"),
        Path(__file__).parent / ".env",
        Path(__file__).parent / "multi_agent_system" / ".env",
    ]
    for p in env_paths:
        if p.exists():
            load_dotenv(p)
            return
    load_dotenv()


def _ensure_repo_root_on_path() -> None:
    repo_root = Path(__file__).resolve().parent
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))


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


@st.cache_resource
def _get_orchestrator():
    _ensure_repo_root_on_path()
    _load_env()

    from multi_agent_system.orchestrator.simple_orchestrator import SimpleOrchestrator
    from multi_agent_system.orchestrator.adapters import (
        NexonAdapter,
        PropertyConsultantAdapter,
        SimulationAdapter,
    )

    api_key = os.getenv("OPENAI_API_KEY", "")
    orch = SimpleOrchestrator(api_key)
    orch.register_agent("simulation", SimulationAdapter())
    orch.register_agent("nexon", NexonAdapter())
    orch.register_agent("property", PropertyConsultantAdapter())
    return orch


def _call_orchestrator(orch, user_input: str) -> dict:
    """Call the orchestrator and return the result dict."""
    return _run_async(
        orch.process_message(
            st.session_state.user_id,
            user_input,
            st.session_state.session_id,
        )
    )


def _process_input(orch, user_input: str) -> None:
    """
    Process any input (typed message or button click):
    - appends user + assistant messages to session state
    - updates session_id and suggested_replies
    """
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.spinner("..."):
        result = _call_orchestrator(orch, user_input)

    st.session_state.session_id = result.get("session_id")
    reply = result.get("reply") or "Sorry — I couldn't generate a reply."
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.suggested_replies = result.get("suggestedReplies", [])


def main() -> None:
    st.set_page_config(page_title="AIRA", layout="centered")
    st.title("AIRA")

    orch = _get_orchestrator()

    # ── Session state initialisation ─────────────────────────────────────────
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hi! I'm Aira, your real estate consultant. How can I help you today?",
            }
        ]
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    if "user_id" not in st.session_state:
        st.session_state.user_id = "streamlit_user"
    if "suggested_replies" not in st.session_state:
        st.session_state.suggested_replies = []
    # pending_action is set when a button is clicked; processed on next run
    if "pending_action" not in st.session_state:
        st.session_state.pending_action = None

    # ── Process a pending button click (runs BEFORE rendering) ───────────────
    if st.session_state.pending_action:
        action = st.session_state.pending_action
        st.session_state.pending_action = None          # clear first to avoid loop
        _process_input(orch, action)

    # ── Render full chat history ──────────────────────────────────────────────
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # ── Pagination buttons (Next / Back) ─────────────────────────────────────
    replies = st.session_state.get("suggested_replies", [])
    if replies:
        btn_cols = st.columns(len(replies))
        for i, btn_label in enumerate(replies):
            with btn_cols[i]:
                if st.button(btn_label, key=f"sugg_{i}_{btn_label}", use_container_width=True):
                    st.session_state.pending_action = btn_label
                    st.session_state.suggested_replies = []   # hide buttons while loading
                    st.rerun()

    # ── Free-text chat input ──────────────────────────────────────────────────
    prompt = st.chat_input("Message AIRA…")
    if not prompt:
        return

    _process_input(orch, prompt)
    st.rerun()   # re-render so new messages + fresh buttons are shown


if __name__ == "__main__":
    main()
