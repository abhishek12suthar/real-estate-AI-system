from .settings import get_settings, Settings
from dotenv import load_dotenv
from pathlib import Path


def load_root_dotenv() -> None:
	"""Load the consolidated `.env` file placed in the `multi_agent_system` folder.

	This searches parent directories for a folder named `multi_agent_system` and
	loads the `.env` file located there if present. Calling this from sub-packages
	ensures all agents use the same centralized environment file.
	"""
	current = Path(__file__).resolve()
	for parent in current.parents:
		if parent.name == "multi_agent_system":
			env_path = parent / ".env"
			if env_path.exists():
				load_dotenv(dotenv_path=str(env_path))
			return


__all__ = ["get_settings", "Settings", "load_root_dotenv"]

