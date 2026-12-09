"""A chat model that follows a script. For tests and offline runs: no key, no network.

It replies with a fixed list of messages in order, and repeats the last one after that. It
reports rough token counts, so the meter and the trace are exercised as with a real model.
"""

from __future__ import annotations

import json
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import PrivateAttr


def call(name: str, **args) -> AIMessage:
    """A scripted reply that calls one tool."""
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": ""}])


def say(text: str) -> AIMessage:
    """A scripted reply with no tool call, which ends the run."""
    return AIMessage(content=text)


def _rough_tokens(value: Any) -> int:
    return max(1, len(value if isinstance(value, str) else json.dumps(value, default=str)) // 4)


class ScriptedChatModel(BaseChatModel):
    script: list[AIMessage]
    model_name: str = "scripted"
    _turn: int = PrivateAttr(default=0)
    _seen: list = PrivateAttr(default_factory=list)

    @property
    def seen(self) -> list:
        """The messages of the latest call, so a test can read what the model was shown."""
        return self._seen

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        turn = self._turn
        self._turn += 1
        self._seen = list(messages)
        scripted = self.script[min(turn, len(self.script) - 1)]
        calls = [{**c, "id": f"call-{turn}-{k}"} for k, c in enumerate(scripted.tool_calls)]
        tokens_in = sum(_rough_tokens(m.content) for m in messages)
        tokens_out = _rough_tokens(scripted.content) + sum(_rough_tokens(c["args"]) for c in calls)
        message = AIMessage(
            content=scripted.content, tool_calls=calls,
            usage_metadata={"input_tokens": tokens_in, "output_tokens": tokens_out,
                            "total_tokens": tokens_in + tokens_out},
        )
        return ChatResult(generations=[ChatGeneration(message=message)])
