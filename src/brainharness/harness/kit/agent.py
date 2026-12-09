"""Putting the floor together: one prompt, a few tools, one piece of middleware.

Nothing else is added here. Planning tools, file tools, memory files, skills, subagents and
compaction are additions, and each comes in only after a trace shows the failure it fixes.
See DESIGN.md section 18.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence

import langchain
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool

from ..trace import TraceRecorder
from .meter import Limits, Meter
from .middleware import KitMiddleware


def version_of(text: str) -> str:
    """A short, stable name for one exact text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def tool_version(tool: BaseTool) -> str:
    """Changes when the tool's name, description or arguments change."""
    schema = tool.args_schema.model_json_schema() if hasattr(tool.args_schema, "model_json_schema") else {}
    return version_of(json.dumps([tool.name, tool.description, schema], sort_keys=True))


GRAPHS = ("floor", "deep")


def graph_version(graph: str) -> str:
    if graph == "deep":
        from importlib.metadata import version

        return f"create_deep_agent, deepagents {version('deepagents')}: planning, files, one subagent, summarization"
    return f"create_agent tool loop, langchain {langchain.__version__}"


def surfaces(prompt: str, tools: Sequence[BaseTool], limits: Limits, context: str, sandbox: str,
             graph: str = "floor") -> dict[str, str]:
    """The version of every part of an agent that can be changed. Goes into the setting.

    ``tools`` are ours. What the Deep Agents graph adds of its own (a planning tool, file
    tools, a subagent, summarization, its prompt text) is one part: the graph.
    """
    parts = {
        "prompt": version_of(prompt),
        "graph": graph_version(graph),
        "tools": ",".join(sorted(t.name for t in tools)),
        "context": context,
        "meter": "after each tool result",
        "budget": limits.version(),
        "sandbox": sandbox,
    }
    parts.update({f"tool.{t.name}": tool_version(t) for t in tools})
    return parts


def build_agent(model, tools: Sequence[BaseTool], prompt: str, meter: Meter,
                trace: TraceRecorder | None = None, more_middleware: Sequence = (), graph: str = "floor"):
    """The agent graph and its middleware. The middleware holds the meter and why a run stopped.

    ``more_middleware`` is for what one agent needs beyond the floor. It runs inside the
    kit's own, so the trace and the meter still see every call.

    ``graph`` is ``floor`` (LangChain's ``create_agent`` and nothing else) or ``deep``
    (Deep Agents, which adds a planning tool, file tools, a subagent and summarization).
    On ``deep`` the subagent gets our tools and its own copy of the kit's middleware on the
    same meter, so what it spends is counted and limited like everything else.
    """
    if graph not in GRAPHS:
        raise ValueError(f"unknown graph {graph!r}; use one of {GRAPHS}")
    middleware = KitMiddleware(meter, trace)
    if graph == "floor":
        built = create_agent(model, list(tools), system_prompt=prompt, middleware=[middleware, *more_middleware])
        return built, middleware

    from deepagents import create_deep_agent

    helper = {
        "name": "general-purpose",
        "description": "A helper with the same tools, for one self-contained piece of the work. "
                       "It starts with no memory of this conversation, so the task must say everything it needs.",
        "system_prompt": prompt,
        "tools": list(tools),
        "middleware": [KitMiddleware(meter, trace, who="subagent"), *more_middleware],
    }
    built = create_deep_agent(model=model, tools=list(tools), system_prompt=prompt,
                              middleware=[middleware, *more_middleware], subagents=[helper])
    return built, middleware


def run_agent(graph, first_message: str, limits: Limits) -> dict:
    """One run from one message. The graph's own step limit is set above ours, so ours ends the run."""
    config = {"recursion_limit": limits.model_calls * 4 + 20}
    return graph.invoke({"messages": [HumanMessage(first_message)]}, config=config)
