"""Chat models by role.

A model name with a slash, such as ``vendor/model``, is routed to OpenRouter.
A name without a slash is routed to OpenAI directly.
"""

from __future__ import annotations

import os

from .config import ROLE_VARS, ConfigError, load_env, model_for


def provider_for(model_name: str) -> str:
    return "openrouter" if "/" in model_name else "openai"


# Dollars per million tokens (input, output), with where each figure comes from. A run with
# a money limit refuses a model that is not listed here unless prices are given by hand.
PRICES: dict[str, tuple[float, float, str]] = {
    "gpt-6-luna": (0.10, 0.50, "price listing sites, 2026-12-08; not read on OpenAI's own page"),
    # Small open models through OpenRouter. Proposed, none run yet: they wait for the key.
    "thinkingmachines/inkling-2-mini": (0.06, 0.24, "OpenRouter's public model list, read 2026-12-08"),
    "nvidia/nemotron-3-nano-30b-a3b": (0.06, 0.24, "OpenRouter's public model list, read 2026-12-08"),
    "qwen/qwen4-35b-a3b": (0.06, 0.36, "OpenRouter's public model list, read 2026-12-08"),
    # A larger model, to build the one-time ADE layers (decided 2026-12-09); its own cap, $8.
    "openai/gpt-6.2-sol": (2.00, 10.00, "OpenRouter's public catalogue, /api/v1/models, read 2026-12-09"),
    "gpt-6.2-sol": (2.00, 10.00, "OpenAI's price as OpenRouter's catalogue passes it through, read 2026-12-09; OpenAI's page not read"),
}


def price_of(model_name: str) -> tuple[float, float] | None:
    known = PRICES.get(model_name)
    return (known[0], known[1]) if known else None


def make_model(name: str, **kwargs):
    """A LangChain chat model by name. A name with a slash goes to OpenRouter.

    ``timeout`` is in seconds for every provider. OpenRouter's client counts in
    milliseconds, so it is converted here. Found the hard way: 40 passed straight through
    meant 40 ms, every request timed out, and the client retried in silence for minutes.
    """
    load_env()
    provider = provider_for(name)
    if provider == "openrouter":
        if not os.getenv("OPENROUTER_API_KEY"):
            raise ConfigError(f"{name!r} needs OPENROUTER_API_KEY in .env")
        from langchain_openrouter import ChatOpenRouter

        if kwargs.get("timeout") is not None:
            kwargs["timeout"] = int(kwargs["timeout"] * 1000)

        return ChatOpenRouter(model=name, **kwargs)

    if not os.getenv("OPENAI_API_KEY"):
        raise ConfigError(f"{name!r} needs OPENAI_API_KEY in .env")
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=name, **kwargs)


def get_model(role: str = "reason", **kwargs):
    """Return a LangChain chat model for one of the roles: explore, reason, verify."""
    load_env()
    name = model_for(role)
    if not name:
        raise ConfigError(f"no model set for role {role!r}; set {ROLE_VARS[role]} in .env")
    return make_model(name, **kwargs)
