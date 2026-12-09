"""Engineer as an agent: a ticket in, a built thing out, inside a sandbox.

It is built from the floor of the kit. Its one way to act is ``bash`` in the task's
sandbox. What changes between conditions is how much of the semantic layer it is given:

    none      bash only; the organization's documents are files in the sandbox
    read      plus the model's outline in the first message and ``semantic_describe``
    compiled  plus ``semantic_query`` (code writes and runs the SQL) and ``semantic_compile``
              (code writes the SQL and hands it over, to be put in a script)

The prompt is the same in all three. See DESIGN.md sections 4.2 and 20.
"""

from __future__ import annotations

from pathlib import Path

from langchain_core.tools import BaseTool
from ossie import OssieSemanticModel

from ...brain.checks import QueryFn
from ...brain.semantic import outline
from ..bridge import ActivationMiddleware, make_semantic_tools
from ..eval.primitives import Setting, Task
from ..inquire.agent import BRAIN_USE, LAYERS
from ..kit.agent import build_agent, run_agent, surfaces, tool_version
from ..kit.meter import Limits, Meter
from ..kit.middleware import _model_name
from ..kit.tools import ShellFn, make_bash_tool
from ..trace import TraceRecorder

AGENT_NAME = "engineer-floor"
PROMPT_PATH = Path(__file__).with_name("prompt.md")


LAYER_FILES = (
    "The semantic layer is also in the sandbox, in /app/layer/: semantic_model.yaml, and views.sql, "
    "which creates the datasets the layer defines as queries. To use those datasets in a script, run "
    "con.execute(open('/app/layer/views.sql').read()) on the DuckDB connection, then name them in SQL."
)


OUTLINE_CHARS = 12_000  # above this, the outline leaves out fields; a shell shows 6,000 characters at a time


GENERIC = {"history", "data", "base", "tmp", "table", "view", "model", "union", "join", "agg"}


def _words(text: str) -> set[str]:
    import re

    return {w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w
            for w in re.split(r"[^a-z0-9]+", text.lower()) if len(w) >= 3}


def named_in(ticket: str, model: OssieSemanticModel, limit: int = 8) -> set[str]:
    """The datasets a ticket is about: named whole, or every meaningful word of the table's base name
    in the ticket ("conversation_parts" names stg_intercom__conversation_part_history). Found on
    ADE-bench: an exact match missed the tables tickets describe in their own words."""
    import re

    from ..discover.estate import base_name

    text, words = ticket.lower(), _words(ticket)
    scored = []
    for d in model.datasets:
        table = str(d.source).rsplit(".", 1)[-1].lower() if isinstance(d.source, str) else d.name
        if any(re.search(rf"(?<![a-z0-9_]){re.escape(n)}(?![a-z0-9_])", text) for n in {d.name.lower(), table}):
            scored.append((100, d.name))
            continue
        core = _words(base_name(table).replace("_", " ")) - GENERIC
        if core and core <= words:
            scored.append((len(core), d.name))
    scored.sort(key=lambda x: -x[0])
    return {name for _, name in scored[:limit]}


def first_message(task: Task, model: OssieSemanticModel | None) -> str:
    """The ticket, and the model's outline and where the layer's files are, when it is given."""
    if model is None:
        return task.statement
    from ...brain.semantic import derived_datasets

    files = f"\n\n{LAYER_FILES}" if derived_datasets(model) else "\n\nThe layer is also in /app/layer/semantic_model.yaml."
    focus = named_in(task.statement, model)
    text = outline(model) if not focus and len(outline(model)) <= OUTLINE_CHARS else outline(model, focus=focus)
    return (f"{task.statement}\n\nThe semantic layer for this task, in the Apache Ossie format (use "
            f"`semantic_describe` for any part of it):\n{text}{files}")


class EngineerAgent:
    """Does one build task. ``layer`` says how much of the semantic model it is given."""

    name = AGENT_NAME

    def __init__(
        self, model, semantic_model: OssieSemanticModel, semantic_version: str, layer: str = "none",
        limits: Limits | None = None, prompt: str | None = None, max_rows: int = 40,
        price_in: float | None = None, price_out: float | None = None, role: str = "reason",
        graph: str = "floor", extra_tools: list[BaseTool] | None = None, with_sql: bool = True,
    ):
        self.with_sql = with_sql  # False where the container holds no database, as in a data lake
        self.extra_tools = list(extra_tools or [])  # e.g. the builder's checked edit tools, for self-discovery
        if layer not in LAYERS:
            raise ValueError(f"unknown layer {layer!r}; use one of {LAYERS}")
        self.model = model
        self.semantic_model, self.semantic_version = semantic_model, semantic_version
        self.layer, self.graph = layer, graph
        self.limits = limits or Limits(model_calls=40, tool_calls=60, seconds=900.0)
        self.prompt = prompt if prompt is not None else PROMPT_PATH.read_text(encoding="utf-8")
        self.max_rows = max_rows
        self.price_in, self.price_out = price_in, price_out
        self.role = role
        self.stopped: str | None = None

    def _tools(self, shell: ShellFn | None, run_query: QueryFn | None, trace: TraceRecorder | None,
               layer: str) -> list[BaseTool]:
        tools = [make_bash_tool(shell)]
        if layer != "none":
            tools += make_semantic_tools(self.semantic_model, run_query, trace, self.max_rows,
                                         compiled=layer == "compiled", with_sql=self.with_sql)
        return tools + self.extra_tools

    def setting(self, name: str | None = None) -> Setting:
        """Exactly what this agent is. The three conditions differ in ``brain_use`` only."""
        parts = surfaces(
            self.prompt, self._tools(None, None, None, "none"), self.limits,
            context="full history; the ticket in the first message",
            sandbox="a shell inside the task's container", graph=self.graph,
        )
        for tool in make_semantic_tools(self.semantic_model, None, None, self.max_rows, with_sql=True):
            # The key keeps its first name, "activate.", so that settings stay comparable with earlier records.
            parts[f"activate.{tool.name}"] = tool_version(tool)
        return Setting(
            name=name or f"{self.name}-{self.layer}", agent=self.name, brain=self.semantic_version,
            brain_use=BRAIN_USE[self.layer], models={self.role: _model_name(self.model)}, surfaces=parts,
        )

    def __call__(self, task: Task, shell: ShellFn, run_query: QueryFn, trace: TraceRecorder) -> str:
        meter = Meter(self.limits, self.price_in, self.price_out)
        given = self.semantic_model if self.layer != "none" else None
        graph, middleware = build_agent(
            self.model, self._tools(shell, run_query, trace, self.layer), self.prompt, meter, trace,
            more_middleware=[ActivationMiddleware(self.semantic_model, trace)], graph=self.graph,
        )
        trace.step("node", self.name, event="start", model=_model_name(self.model), layer=self.layer, graph=self.graph)
        state = run_agent(graph, first_message(task, given), self.limits)
        self.stopped = middleware.stopped
        final = state["messages"][-1]
        text = getattr(final, "text", str(final))
        trace.step("node", self.name, event="end", stopped=middleware.stopped,
                   model_calls=meter.model_calls, tool_calls=meter.tool_calls, final=text)
        return text
