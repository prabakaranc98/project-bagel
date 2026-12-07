"""The one piece of middleware every agent has: trace, meter and limits.

It writes each model call and each tool call to the trace, counts them on the meter, adds
the meter to every tool result, and ends the run when a limit is reached.
"""

from __future__ import annotations

import time
from typing import Any

from langchain.agents.middleware import AgentMiddleware, hook_config
from langchain_core.messages import AIMessage, ToolMessage

from ..trace import TraceRecorder
from .meter import Meter


def _model_name(model: Any) -> str:
    return str(getattr(model, "model_name", None) or getattr(model, "model", None) or type(model).__name__)


def _ms(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 2)


class KitMiddleware(AgentMiddleware):
    def __init__(self, meter: Meter, trace: TraceRecorder | None = None):
        super().__init__()
        self.meter = meter
        self.trace = trace
        self.stopped: str | None = None  # the limit that ended the run, if one did

    def _step(self, kind: str, name: str, **fields) -> None:
        if self.trace:
            self.trace.step(kind, name, **fields)

    @hook_config(can_jump_to=["end"])
    def before_model(self, state, runtime) -> dict[str, Any] | None:
        reached = self.meter.reached()
        if reached is None:
            return None
        self.stopped = reached
        self._step("note", "limit", limit=reached, model_calls=self.meter.model_calls,
                   tool_calls=self.meter.tool_calls, seconds=round(self.meter.seconds(), 1))
        return {"jump_to": "end", "messages": [AIMessage(content=f"Stopped by the harness: {reached} reached.")]}

    def wrap_model_call(self, request, handler):
        started = time.perf_counter()
        name = _model_name(request.model)
        try:
            response = handler(request)
        except Exception as exc:
            self._step("model", name, ok=False, error=f"{type(exc).__name__}: {exc}", ms=_ms(started))
            raise
        message = next((m for m in reversed(response.result) if isinstance(m, AIMessage)), None)
        usage = (message.usage_metadata or {}) if message is not None else {}
        tokens_in, tokens_out = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
        cost = self.meter.add_model_call(tokens_in, tokens_out)
        self._step(
            "model", name, ok=True, tokens_in=tokens_in, tokens_out=tokens_out, usd=round(cost, 6),
            ms=_ms(started), messages=len(request.messages),
            text=message.text if message is not None else "",
            calls=[{"name": c["name"], "args": c["args"]} for c in message.tool_calls] if message is not None else [],
        )
        return response

    def wrap_tool_call(self, request, handler):
        started = time.perf_counter()
        call = request.tool_call
        result = handler(request)
        self.meter.add_tool_call()
        if not isinstance(result, ToolMessage):
            self._step("tool", call["name"], args=call["args"], ok=True, ms=_ms(started))
            return result
        failed = result.status == "error"
        text = result.content if isinstance(result.content, str) else str(result.content)
        self._step(
            "tool", call["name"], args=call["args"], ok=not failed, ms=_ms(started), chars=len(text),
            **({"error": text} if failed else {"result": text}),
        )
        if isinstance(result.content, str):
            result = result.model_copy(update={"content": f"{result.content}\n{self.meter.line()}"})
        return result
