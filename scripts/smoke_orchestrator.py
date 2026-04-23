import asyncio
import os
import sys
from pathlib import Path

# Ensure repo root is importable when running as a script
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from multi_agent_system.orchestrator.simple_orchestrator import SimpleOrchestrator
from multi_agent_system.orchestrator.adapters import (
    NexonAdapter,
    PropertyConsultantAdapter,
    SimulationAdapter,
)


async def main() -> None:
    api_key = os.getenv("OPENAI_API_KEY", "")
    orch = SimpleOrchestrator(api_key)
    orch.register_agent("simulation", SimulationAdapter())
    orch.register_agent("nexon", NexonAdapter())
    orch.register_agent("property", PropertyConsultantAdapter())

    user_id = "smoke_user"
    session_id = None

    messages = [
        "hi i want to see the nexon properties.",
        "i want live in saupaulo",
        "i want to see some properties.",
    ]

    for m in messages:
        result = await orch.process_message(user_id, m, session_id)
        session_id = result["session_id"]
        print("MSG:", m)
        print("BOT:", result.get("bot"), "PERSONA:", result.get("persona"))
        print("REPLY:", (result.get("reply") or "")[:250])
        print("---")


if __name__ == "__main__":
    asyncio.run(main())

