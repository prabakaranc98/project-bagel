"""Chat models by role.

A model name with a slash, such as ``vendor/model``, is routed to OpenRouter.
A name without a slash is routed to OpenAI directly.
"""

from __future__ import annotations

import os

from .config import ROLE_VARS, ConfigError, load_env, model_for


def provider_for(model_name: str) -> str:
    return "openrouter" if "/" in model_name else "openai"


def get_model(role: str = "reason", **kwargs):
    """Return a LangChain chat model for one of the roles: explore, reason, verify."""
    load_env()
    name = model_for(role)
    if not name:
        raise ConfigError(f"no model set for role {role!r}; set {ROLE_VARS[role]} in .env")

    provider = provider_for(name)
    if provider == "openrouter":
        if not os.getenv("OPENROUTER_API_KEY"):
            raise ConfigError(f"{name!r} needs OPENROUTER_API_KEY in .env")
        from langchain_openrouter import ChatOpenRouter

        return ChatOpenRouter(model=name, **kwargs)

    if not os.getenv("OPENAI_API_KEY"):
        raise ConfigError(f"{name!r} needs OPENAI_API_KEY in .env")
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=name, **kwargs)
