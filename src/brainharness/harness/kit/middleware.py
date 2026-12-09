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


# Failures of the connection, by the name of the error. They say nothing about the model or
# the task, so the call is made again. Found with a real provider that dropped one call in three.
TRANSPORT_ERRORS = ("RemoteProtocolError", "ReadError", "ReadTimeout", "ConnectError", "ConnectTimeout",
                    "APIConnectionError", "APITimeoutError", "InternalServerError", "ServiceUnavailableError",
                    # a provider's rate limit: found on the whole-benchmark run, where two runs were lost to it
                    "RateLimitError", "OpenAIRateLimitError")
RETRY_WAITS = (2.0, 6.0, 15.0)  # seconds before the second, third and fourth try


def is_transport_error(exc: BaseException) -> bool:
    """True when the error, or any class it derives from, is a transport error.

    Wrappers rename errors: langchain_openai raises ``OpenAIConnectionError``, a subclass of
    openai's ``APIConnectionError``. Matching the name alone missed it, and dropped connections
    ended runs on the learning evaluation and on data-eng-bench.
    """
    return any(cls.__name__ in TRANSPORT_ERRORS for cls in type(exc).__mro__)


class KitMiddleware(AgentMiddleware):
    def __init__(self, meter: Meter, trace: TraceRecorder | None = None, who: str | None = None):
        super().__init__()
        self.meter = meter
        self.trace = trace
        self.who = who  # set for a subagent, so its steps can be told apart in the trace
        self.retry_waits = RETRY_WAITS
        self.stopped: str | None = None  # the limit that ended the run, if one did

    def _step(self, kind: str, name: str, **fields) -> None:
        if self.trace:
            if self.who:
                fields["who"] = self.who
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
        name = _model_name(request.model)
        for attempt, wait in enumerate((*self.retry_waits, None)):
            started = time.perf_counter()
            try:
                response = handler(request)
                break
            except Exception as exc:
                retry = is_transport_error(exc) and wait is not None
                self._step("model", name, ok=False, error=f"{type(exc).__name__}: {exc}", ms=_ms(started),
                           attempt=attempt + 1, retried=retry)
                if not retry:
                    raise
                time.sleep(wait)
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
