"""Inquire as an agent: one question in, one answer out.

It is built from the floor of the kit, on either graph: LangChain's plain tool loop, or
Deep Agents. What changes between conditions is how much of the semantic layer the agent
is given, and nothing else:

    none      read-only SQL, the raw schema, the environment's documents
    read      the same, plus the model's outline in the first message and ``semantic_describe``
    compiled  the same, plus ``semantic_query``: the agent names metrics and dimensions,
              and code writes the SQL

The prompt is the same in all three. See DESIGN.md sections 20.3 and 20.4.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Sequence
from pathlib import Path

from langchain_core.tools import BaseTool
from ossie import OssieSemanticModel

from ...brain.checks import QueryFn
from ...brain.semantic import outline, view_statements
from ..bridge import ActivationMiddleware, make_semantic_tools
from ..adapters.base import Profile
from ..eval.primitives import Setting, Task
from ..kit.agent import build_agent, run_agent, surfaces, tool_version
from ..kit.meter import Limits, Meter
from ..kit.middleware import _model_name
from ..kit.tools import make_sql_tool
from ..trace import TraceRecorder

# The name stays the same on either graph: the floor of the kit is under both, and the graph
# is recorded as its own part of the setting.
AGENT_NAME = "inquire-floor"
PROMPT_PATH = Path(__file__).with_name("prompt.md")
LAYERS = ("none", "read", "compiled")
# How each condition uses the brain, in the words of the setting: push (put in the first
# message), pull (read on request), compile (code writes the query).
BRAIN_USE = {"none": [], "read": ["push", "pull"], "compiled": ["push", "pull", "compile"]}


def model_version(path: Path | str) -> str:
    """A short name for one exact semantic model file."""
    return "semantic:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


_ANSWER_LINE = re.compile(r"(?im)^\s*\**\s*answer\s*\**\s*:\s*\**\s*(.*?)\s*\**\s*$")


def extract_answer(text: str) -> str | None:
    """The answer in a final reply, or None when the reply is empty.

    The text after the last ``Answer:`` is the answer. It may be empty: some questions have
    an empty answer. When that line holds nothing and text follows it, the next line is
    the answer. A reply with no ``Answer:`` line at all is read by its last line: a
    benchmark's own format rules often say "just the value", and a model that follows them
    drops our prefix. We found this in traces, where one reply in five was the bare answer.
    """
    lines = [line.strip() for line in (text or "").splitlines()]
    found = [(i, m.group(1).strip()) for i, line in enumerate(lines) if (m := _ANSWER_LINE.match(line))]
    if found:
        i, answer = found[-1]
        if answer:
            return answer
        following = [line for line in lines[i + 1:] if line]
        return following[0] if following else ""
    written = [line for line in lines if line]
    return written[-1].strip("*").strip() if written else None


Document = Path | tuple[str, str]  # a file, or a name with its text


def _document(document: Document) -> tuple[str, str]:
    if isinstance(document, tuple):
        return document
    return document.name, document.read_text(encoding="utf-8")


def first_message(task: Task, profile: Profile, documents: Sequence[Document],
                  model: OssieSemanticModel | None) -> str:
    """The question, the raw schema, the documents, and the model's outline when it is given."""
    lines = [task.statement, "", f"The database ({profile.engine}), as a probe found it:"]
    for table in profile.tables:
        columns = ", ".join(f"{name} {kind}" for name, kind in table.columns)
        lines.append(f"- {table.qualified}, {table.rows} rows: {columns}")
    if model is not None:
        lines += ["", "The semantic model of this database (use `semantic_describe` for any part of it):", outline(model)]
    for name, text in map(_document, documents):
        lines += ["", f"Document: {name}", "-----", text.strip(), "-----"]
    return "\n".join(lines)


class InquireAgent:
    """Answers one task. ``layer`` says how much of the semantic model it is given."""

    name = AGENT_NAME

    def __init__(
        self, model, semantic_model: OssieSemanticModel, semantic_version: str, layer: str = "none",
        documents: Sequence[Document] = (), limits: Limits | None = None, prompt: str | None = None,
        max_rows: int = 40, price_in: float | None = None, price_out: float | None = None,
        role: str = "reason", graph: str = "floor",
    ):
        if layer not in LAYERS:
            raise ValueError(f"unknown layer {layer!r}; use one of {LAYERS}")
        self.graph = graph
        self.model = model
        self.semantic_model, self.semantic_version = semantic_model, semantic_version
        self.layer = layer
        self.documents = list(documents)
        self.limits = limits or Limits(model_calls=30, tool_calls=40, seconds=600.0)
        self.prompt = prompt if prompt is not None else PROMPT_PATH.read_text(encoding="utf-8")
        self.max_rows = max_rows
        self.price_in, self.price_out = price_in, price_out
        self.role = role
        self.stopped: str | None = None

    def _tools(self, run_query: QueryFn | None, trace: TraceRecorder | None, layer: str) -> list[BaseTool]:
        tools = [make_sql_tool(run_query, self.max_rows)]
        if layer != "none":
            tools += make_semantic_tools(self.semantic_model, run_query, trace, self.max_rows,
                                         compiled=layer == "compiled")
        return tools

    def setting(self, name: str | None = None) -> Setting:
        """Exactly what this agent is. The three conditions differ in ``brain_use`` only.

        The semantic model's version is recorded in every condition, used or not. Every
        activation tool's version is recorded too, so a change to one of them shows up
        even in a setting that has it switched off.
        """
        parts = surfaces(
            self.prompt, self._tools(None, None, "none"), self.limits,
            context="full history; question, probe profile and documents in the first message",
            sandbox="read-only connection, no shell", graph=self.graph,
        )
        for tool in make_semantic_tools(self.semantic_model, None, None, self.max_rows):
            # The key keeps its first name, "activate.", so that settings stay comparable with earlier records.
            parts[f"activate.{tool.name}"] = tool_version(tool)
        parts["documents"] = ",".join(_document(d)[0] for d in self.documents)
        return Setting(
            name=name or f"{self.name}-{self.layer}", agent=self.name, brain=self.semantic_version,
            brain_use=BRAIN_USE[self.layer], models={self.role: _model_name(self.model)}, surfaces=parts,
        )

    def __call__(self, task: Task, profile: Profile, run_query: QueryFn, trace: TraceRecorder) -> str | None:
        meter = Meter(self.limits, self.price_in, self.price_out)
        given = self.semantic_model if self.layer != "none" else None
        # The middleware always holds the model: it only watches, so that runs without the
        # layer can be asked the same questions about what they read.
        graph, middleware = build_agent(
            self.model, self._tools(run_query, trace, self.layer), self.prompt, meter, trace,
            more_middleware=[ActivationMiddleware(self.semantic_model, trace)], graph=self.graph,
        )
        trace.step("node", self.name, event="start", model=_model_name(self.model), layer=self.layer, graph=self.graph)
        if given is not None:  # the layer's own datasets exist only when the layer is given
            statements = view_statements(given)
            for statement in statements:
                run_query(statement)
            if statements:
                trace.step("note", "views", installed=len(statements))
        state = run_agent(graph, first_message(task, profile, self.documents, given), self.limits)
        self.stopped = middleware.stopped
        final = state["messages"][-1]
        text = getattr(final, "text", str(final))
        answer = extract_answer(text)
        trace.step("node", self.name, event="end", stopped=middleware.stopped, answer=answer,
                   model_calls=meter.model_calls, tool_calls=meter.tool_calls, final=text)
        return answer
