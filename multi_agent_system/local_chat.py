"""
Local console chatbot for talking directly to the Aira orchestrator (no FastAPI needed).

This lets you test the orchestrator "brain" and both sub-agents from a simple CLI.

Usage (from project root):

    cd "d:\\Aira original multi bot system"
    .\\venv\\Scripts\\Activate.ps1
    python -m multi_agent_system.local_chat
"""
from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Dict, Any

from .orchestrator.langgraph_orchestrator import AiraOrchestrator
from .shared import get_settings


async def run_chat() -> None:
    """Interactive local chat loop that talks directly to the orchestrator."""

    settings = get_settings()
    orchestrator = AiraOrchestrator(openai_api_key=settings.openai_api_key)

    user_id = f"local_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    session_id = user_id

    print("=" * 70)
    print("🧠  Aira Orchestrator - Local Chat")
    print("=" * 70)
    print(f"User ID: {user_id}")
    print("Model:", settings.orchestrator_model)
    print("\nType your message and press Enter.")
    print("Commands: 'history' (not stored), 'quit'/'exit' to stop.")
    print("=" * 70)
    print()

    history: list[Dict[str, Any]] = []

    while True:
        try:
            text = input("You: ").strip()
        except EOFError:
            print("\n[EOF] Exiting.")
            break

        if not text:
            continue

        if text.lower() in {"quit", "exit"}:
            print("Bye! 👋")
            break

        print("\n⏳ Processing with orchestrator...")

        try:
            result = await orchestrator.handle_message(
                user_id=user_id,
                message=text,
                session_id=session_id,
            )
        except Exception as exc:
            print(f"❌ Error calling orchestrator: {exc}")
            print()
            continue

        bot = result.get("bot", "orchestrator")
        reply = result.get("reply", "")
        decision = result.get("decision") or {}
        payload = result.get("payload") or {}

        history.append(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "user": text,
                "bot": bot,
                "reply": reply,
                "decision": decision,
            }
        )

        print(f"\n🤖 {bot.upper()}: {reply}\n")

        # Compact routing summary
        action = decision.get("action") or "unknown"
        confidence = decision.get("confidence")
        if isinstance(confidence, (int, float)):
            conf_str = f"{confidence * 100:.0f}%"
        else:
            conf_str = "N/A"

        print("📊 Routing:")
        print(f"   • action     : {action}")
        print(f"   • confidence : {conf_str}")

        slots = decision.get("slots") or {}
        if slots:
            print(f"   • entities   : {slots}")

        extracted = payload.get("extracted_data") or {}
        if extracted:
            print(f"   • extracted_data: {extracted}")

        print("\n" + "-" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(run_chat())


