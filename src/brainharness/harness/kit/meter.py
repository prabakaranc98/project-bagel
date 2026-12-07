"""Limits, and the meter that counts against them.

The meter is the one thing the harness tells the model about itself while it works: how
much it has used and how much is left. The model decides what to do with that.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Limits:
    model_calls: int = 40
    tool_calls: int = 80
    seconds: float = 900.0
    usd: float | None = None  # enforced only when prices are known

    def version(self) -> str:
        return (f"model_calls={self.model_calls},tool_calls={self.tool_calls},"
                f"seconds={self.seconds:g},usd={self.usd}")


def _k(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


@dataclass
class Meter:
    limits: Limits = field(default_factory=Limits)
    price_in: float | None = None  # dollars per million input tokens
    price_out: float | None = None  # dollars per million output tokens
    started: float = field(default_factory=time.perf_counter)
    model_calls: int = 0
    tool_calls: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    context_tokens: int = 0  # input tokens of the latest model call
    usd: float = 0.0

    @property
    def priced(self) -> bool:
        return self.price_in is not None and self.price_out is not None

    def seconds(self) -> float:
        return time.perf_counter() - self.started

    def add_model_call(self, tokens_in: int, tokens_out: int) -> float:
        """Count one model call. Returns what it cost, or 0.0 when prices are not known."""
        self.model_calls += 1
        self.tokens_in += tokens_in
        self.tokens_out += tokens_out
        self.context_tokens = tokens_in
        cost = (tokens_in * self.price_in + tokens_out * self.price_out) / 1e6 if self.priced else 0.0
        self.usd += cost
        return cost

    def add_tool_call(self) -> None:
        self.tool_calls += 1

    def reached(self) -> str | None:
        """The first limit that has been reached, in words, or None."""
        limits = self.limits
        if self.model_calls >= limits.model_calls:
            return f"model call limit ({limits.model_calls})"
        if self.tool_calls >= limits.tool_calls:
            return f"tool call limit ({limits.tool_calls})"
        if self.seconds() >= limits.seconds:
            return f"time limit ({limits.seconds:g} s)"
        if limits.usd is not None and self.priced and self.usd >= limits.usd:
            return f"money limit (${limits.usd:.2f})"
        return None

    def line(self) -> str:
        """What the model sees after each tool result."""
        limits = self.limits
        parts = [
            f"model calls {self.model_calls} of {limits.model_calls}",
            f"tool calls {self.tool_calls} of {limits.tool_calls}",
            f"context {_k(self.context_tokens)} tokens",
            f"used {_k(self.tokens_in)} in, {_k(self.tokens_out)} out",
            f"{self.seconds():.0f} s of {limits.seconds:g} s",
        ]
        if self.priced:
            cap = f" of ${limits.usd:.2f}" if limits.usd is not None else ""
            parts.append(f"${self.usd:.3f}{cap}")
        return "[meter] " + " · ".join(parts)
