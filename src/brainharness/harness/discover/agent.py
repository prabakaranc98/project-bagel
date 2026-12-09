"""Discover as an agent, built from the floor of the kit and one more tool: ``propose``.

The agent looks at the data through ``sql`` and writes to the brain through ``propose``.
The statement's own check decides admission. The agent never does.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Literal

from langchain_core.tools import BaseTool, StructuredTool, ToolException
from pydantic import BaseModel, Field

from ...brain.checks import QueryFn, run_check, save_checked
from ...brain.schema import Evidence, Statement, StatementType
from ...brain.store import Brain
from ..adapters.base import Profile
from ..eval.primitives import Setting, Task
from ..kit.agent import build_agent, run_agent, surfaces
from ..kit.meter import Limits, Meter
from ..kit.middleware import _model_name
from ..kit.tools import make_sql_tool
from ..trace import TraceRecorder

AGENT_NAME = "discover-floor"
PROMPT_PATH = Path(__file__).with_name("prompt.md")

# The level each type sits on. BRAIN.md section 2.
LEVELS = {
    StatementType.entity: 1, StatementType.key: 1, StatementType.attribute: 1,
    StatementType.relationship: 2, StatementType.metric: 2, StatementType.rule: 3,
}

PROPOSE_DESCRIPTION = (
    "Record one statement about the database in the brain. The brain runs the check itself: "
    "zero rows admits the statement; any rows reject it, and it is kept as rejected. "
    "A proposal is refused, and nothing is recorded, when the check does not run, when an "
    "anchor is not a column of this database, or when the check never reads a table the "
    "statement is about. "
    "Types: key (these columns together identify one row), relationship (rows of one table "
    "refer to rows of another), attribute (what a column or a coded value means), rule (a "
    "condition the data always meets), metric (how a number is computed), entity (what one "
    "row of a table stands for)."
)


class ProposeArgs(BaseModel):
    type: Literal["key", "relationship", "attribute", "rule", "metric", "entity"]
    statement: str = Field(min_length=1, description="One sentence that says what is true.")
    anchors: list[str] = Field(
        min_length=1, description="The columns the statement is about, each written schema.table.column.")
    check: str = Field(
        min_length=1,
        description="A read-only query that returns zero rows when the statement holds, "
                    "and the offending rows when it does not.")


def _new_id(brain: Brain, stype: StatementType, anchors: list[str]) -> str:
    slug = re.sub(r"[^a-z0-9_.-]", "_", "-".join(anchors))
    base, n = f"{stype.value}.{slug}", 1
    candidate = base
    while candidate in brain:  # an earlier, rejected proposal keeps its id and its history
        n += 1
        candidate = f"{base}-{n}"
    return candidate


def make_propose_tool(
    brain: Brain, run_query: QueryFn, columns: set[str],
    trace: TraceRecorder | None = None, found_by: str = AGENT_NAME,
) -> BaseTool:
    """``columns`` holds every column of the environment as lower-case schema.table.column."""

    def note(name: str, **fields) -> None:
        if trace:
            trace.step("brain", name, **fields)

    def refuse(reason: str):
        note("-", action="refused", reason=reason)
        raise ToolException(f"refused: {reason} Nothing was recorded.")

    def propose(type: str, statement: str, anchors: list[str], check: str) -> str:
        anchors = sorted({a.strip().lower() for a in anchors})
        unknown = [a for a in anchors if a not in columns]
        if unknown:
            refuse(f"not a column of this database: {', '.join(unknown)}. "
                   "Write each anchor as schema.table.column.")
        unread = sorted({a.rsplit(".", 1)[0] for a in anchors if a.rsplit(".", 1)[0] not in check.lower()})
        if unread:
            refuse(f"the check never reads {', '.join(unread)}. "
                   "A check has to read the tables the statement is about.")

        stype = StatementType(type)
        for held in brain.deliverable():
            if held.type is stype and sorted(held.anchors) == anchors:
                note(held.id, action="duplicate")
                return f"already in the brain as {held.id}. Nothing was changed."

        proposed = Statement(
            id=_new_id(brain, stype, anchors), type=stype, level=LEVELS[stype],
            statement=statement.strip(), anchors=anchors, check=check.strip(), found_by=found_by,
            evidence=[Evidence(kind="trace", ref=f"{trace.path.parent.name}/trace.jsonl" if trace else found_by)],
        )
        result = run_check(proposed, run_query)
        if result.error:
            refuse(f"the check did not run: {result.error}.")
        note(proposed.id, action="propose", type=stype.value)
        save_checked(brain, proposed, result)
        note(proposed.id, action="check", passed=result.passed, rows=result.rows)
        if result.passed:
            return f"admitted as {proposed.id}: the check returned 0 rows."
        return (f"rejected: the check returned {result.rows} row{'' if result.rows == 1 else 's'}, so the "
                f"statement does not hold as written. It is kept as {proposed.id}, rejected.")

    return StructuredTool.from_function(
        propose, name="propose", description=PROPOSE_DESCRIPTION,
        args_schema=ProposeArgs, handle_tool_error=True,
    )


def first_message(task: Task, profile: Profile) -> str:
    """What the agent is told at the start: the task, and what the probe found."""
    lines = [task.statement, "", f"The database ({profile.engine}), as the probe found it:"]
    for table in profile.tables:
        columns = ", ".join(f"{name} {kind}" for name, kind in table.columns)
        lines.append(f"- {table.qualified}, {table.rows} rows: {columns}")
    return "\n".join(lines)


class DiscoverAgent:
    """A way of doing Discover that the runner can call, like the mechanical baseline."""

    name = AGENT_NAME

    def __init__(
        self, model, task: Task, limits: Limits | None = None, prompt: str | None = None,
        max_rows: int = 40, price_in: float | None = None, price_out: float | None = None,
        role: str = "reason",
    ):
        self.model = model
        self.task = task
        self.limits = limits or Limits()
        self.prompt = prompt if prompt is not None else PROMPT_PATH.read_text(encoding="utf-8")
        self.max_rows = max_rows
        self.price_in, self.price_out = price_in, price_out
        self.role = role
        self.stopped: str | None = None

    def _tools(self, run_query, brain, columns, trace) -> list[BaseTool]:
        return [make_sql_tool(run_query, self.max_rows),
                make_propose_tool(brain, run_query, columns, trace, self.name)]

    def setting(self, name: str | None = None) -> Setting:
        """Exactly what this agent is, part by part. Two agents can be compared through it."""
        tools = self._tools(None, None, set(), None)  # read for their definitions only
        return Setting(
            name=name or self.name, agent=self.name, models={self.role: _model_name(self.model)},
            surfaces=surfaces(
                self.prompt, tools, self.limits,
                context="full history; probe profile in the first message",
                sandbox="read-only connection, no shell",
            ),
        )

    def __call__(self, profile: Profile, run_query: QueryFn, brain: Brain, trace: TraceRecorder) -> dict:
        columns = {f"{t.qualified}.{name}".lower() for t in profile.tables for name, _ in t.columns}
        meter = Meter(self.limits, self.price_in, self.price_out)
        graph, middleware = build_agent(self.model, self._tools(run_query, brain, columns, trace),
                                        self.prompt, meter, trace)
        trace.step("node", self.name, event="start", model=_model_name(self.model))
        state = run_agent(graph, first_message(self.task, profile), self.limits)
        self.stopped = middleware.stopped
        final = state["messages"][-1]
        trace.step("node", self.name, event="end", stopped=middleware.stopped,
                   model_calls=meter.model_calls, tool_calls=meter.tool_calls,
                   final=getattr(final, "text", str(final)))
        return {"stopped": middleware.stopped, "model_calls": meter.model_calls, "tool_calls": meter.tool_calls}
