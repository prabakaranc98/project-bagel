"""Settings read from the environment and from ``.env``.

Nothing here ever returns or prints a key's value. Callers can ask only whether a key is set.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]

KEY_NAMES = ("OPENROUTER_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY")

# The three model roles. A verifying model should come from a different family
# than the model whose work it checks.
ROLE_VARS = {"explore": "MODEL_EXPLORE", "reason": "MODEL_REASON", "verify": "MODEL_VERIFY", "build": "MODEL_BUILD"}


class ConfigError(RuntimeError):
    """A setting the caller needs is missing."""


def load_env(path: Path | None = None) -> Path:
    """Load ``.env`` without overriding variables that are already set."""
    env_path = path or ROOT / ".env"
    load_dotenv(env_path, override=False)
    return env_path


def key_status() -> dict[str, bool]:
    """Which keys are set. Values are never exposed."""
    return {name: bool(os.getenv(name, "").strip()) for name in KEY_NAMES}


def model_for(role: str) -> str | None:
    """The model name configured for a role, or None."""
    if role not in ROLE_VARS:
        raise ConfigError(f"unknown role {role!r}; use one of {sorted(ROLE_VARS)}")
    return os.getenv(ROLE_VARS[role], "").strip() or None
