"""The improver: an agent that reads a scored batch and makes small, checked edits to the layer.

It sees which questions an agent got wrong, the answers it gave, and the queries it ran.
It never sees an expected answer. It edits the layer only through three tools, and an edit
is admitted only if the layer still loads as Apache Ossie and passes every check against the
data that it passed before. The improver does not decide admission; the checks do.
"""

from __future__ import annotations

import copy
import json
import re
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from langchain_core.tools import BaseTool, StructuredTool, ToolException
from pydantic import BaseModel, Field

from ...brain.semantic import check_model, load_model, outline, view_statements
from ..bridge.tools import describe
from ..eval.primitives import Record
from ..kit.agent import build_agent, run_agent
from ..kit.meter import Limits, Meter
from ..kit.middleware import _model_name
from ..kit.tools import make_sql_tool
from ..trace import TraceRecorder, read_trace

PROMPT_PATH = Path(__file__).with_name("prompt.md")
MAX_NOTE = 700  # characters in one note; a long note is a sign of fitting one question


def _literal(dumper, text):
    return dumper.represent_scalar("tag:yaml.org,2002:str", text, style="|" if "\n" in text else None)


class _Dumper(yaml.SafeDumper):
    pass


_Dumper.add_representer(str, _literal)


@dataclass
class Edit:
    kind: str  # note, dataset or metric
    target: str
    summary: str
    admitted: bool
    reason: str = ""


@dataclass
class LayerEditor:
    """A working copy of a layer. An edit is admitted only if the result loads, validates,
    and passes every check the layer passed before it."""

    path: Path
    open_query: Callable  # returns a fresh read-only query function, usable as a context manager
    doc: dict = field(init=False)
    edits: list[Edit] = field(default_factory=list)

    def __post_init__(self):
        self.doc = yaml.safe_load(Path(self.path).read_text(encoding="utf-8"))
        self._failing = self._failures(self.doc)[1]

    # -- checking --------------------------------------------------------------------------
    def _failures(self, doc: dict) -> tuple[object, set[tuple[str, str]]]:
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False, encoding="utf-8") as f:
            yaml.dump(doc, f, Dumper=_Dumper, sort_keys=False, width=110)
        model = load_model(f.name)  # raises if the document is not valid Ossie
        with self.open_query() as run:
            for statement in view_statements(model):
                run(statement)
            results = check_model(model, run)
        return model, {(r.kind, r.name) for r in results if r.passed is False}

    def _admit(self, new_doc: dict, kind: str, target: str, summary: str) -> str:
        try:
            _, failing = self._failures(new_doc)
        except Exception as exc:
            self.edits.append(Edit(kind, target, summary, False, f"not valid: {exc}"))
            raise ToolException(f"refused: the layer would not be valid Ossie: {str(exc)[:300]}") from None
        new = failing - self._failing
        if new:
            names = ", ".join(f"{k} {n}" for k, n in sorted(new))[:400]
            self.edits.append(Edit(kind, target, summary, False, f"breaks checks: {names}"))
            raise ToolException(f"refused: the edit breaks checks against the data: {names}")
        self.doc = new_doc
        self.edits.append(Edit(kind, target, summary, True))
        return f"admitted: {summary}"

    def model(self):
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False, encoding="utf-8") as f:
            yaml.dump(self.doc, f, Dumper=_Dumper, sort_keys=False, width=110)
        return load_model(f.name)

    def save(self, path: Path | str, header: str) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        body = yaml.dump(self.doc, Dumper=_Dumper, sort_keys=False, width=110, allow_unicode=True)
        path.write_text(header + "\n" + body, encoding="utf-8")
        return path

    # -- edits -----------------------------------------------------------------------------
    def _find(self, doc: dict, target: str) -> dict:
        if target in ("", "model", doc.get("name")):
            return doc
        name, _, part = target.partition(".")
        dataset = next((d for d in doc.get("datasets", []) if d["name"] == name), None)
        if dataset is None:
            raise ToolException(f"refused: no dataset {name!r}. Datasets: {', '.join(d['name'] for d in doc.get('datasets', []))}")
        if not part:
            return dataset
        for collection in ("fields", "metrics"):
            for item in dataset.get(collection) or []:
                if item["name"] == part:
                    return item
        raise ToolException(f"refused: {name} has no field or metric {part!r}")

    def note(self, target: str, text: str) -> str:
        text = text.strip()
        if not text or len(text) > MAX_NOTE:
            raise ToolException(f"refused: a note must be 1 to {MAX_NOTE} characters; write one rule, in general terms")
        doc = copy.deepcopy(self.doc)
        node = self._find(doc, target)
        context = node.get("ai_context")
        if isinstance(context, str) or context is None:
            context = {"instructions": context} if context else {}
        before = (context.get("instructions") or "").strip()
        context["instructions"] = f"{before} {text}".strip() if before else text
        node["ai_context"] = context
        return self._admit(doc, "note", target, f"note on {target}: {text[:120]}")

    def dataset(self, name: str, description: str, sql: str, primary_key: Sequence[str], fields: Sequence[str],
                metrics: Sequence[dict] = ()) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9_]{1,60}", name):
            raise ToolException("refused: a dataset name is lower case letters, digits and underscores")
        doc = copy.deepcopy(self.doc)
        if any(d["name"] == name for d in doc.get("datasets", [])):
            raise ToolException(f"refused: a dataset {name!r} exists already")
        if not re.match(r"\s*(select|with)\b", sql, re.I):
            raise ToolException("refused: the SQL must be one SELECT or WITH query over the tables")
        dataset = {"name": name, "source": sql.strip() + "\n", "primary_key": list(primary_key), "description": description,
                   "fields": [{"name": f, "expression": {"sql": f}} for f in fields]}
        if metrics:
            dataset["metrics"] = [{"name": m["name"], "expression": {"sql": m["sql"]},
                                   **({"description": m["description"]} if m.get("description") else {})} for m in metrics]
        doc.setdefault("datasets", []).append(dataset)
        return self._admit(doc, "dataset", name, f"dataset {name}: {description[:120]}")

    def metric(self, dataset: str, name: str, sql: str, description: str) -> str:
        doc = copy.deepcopy(self.doc)
        node = self._find(doc, dataset)
        if "source" not in node:
            raise ToolException("refused: a metric belongs to a dataset")
        node.setdefault("metrics", []).append({"name": name, "expression": {"sql": sql}, "description": description})
        return self._admit(doc, "metric", f"{dataset}.{name}", f"metric {dataset}.{name}: {description[:120]}")


# ----------------------------------------------------------------------------------------
# What the improver may read about a batch: never an expected answer
# ----------------------------------------------------------------------------------------
@dataclass
class BatchRun:
    record: Record
    trace_path: Path
    right: bool  # the environment's verdict


def _queries(steps: list[dict]) -> list[str]:
    return [str(s["args"].get("query", "")) for s in steps if s.get("kind") == "tool" and s.get("name") == "sql"]


def batch_summary(runs: Sequence[BatchRun]) -> str:
    wrong = [r for r in runs if not r.right]
    lines = [f"{len(runs)} questions in this batch; {len(runs) - len(wrong)} right, {len(wrong)} wrong.",
             "Wrong ones (id | question | the answer the agent gave | parts of the layer it read | queries it ran):"]
    for r in wrong:
        steps = read_trace(r.trace_path)
        read = sorted({n for s in steps if s.get("kind") == "brain" and s.get("action") == "describe"
                       for k in ("datasets", "metrics", "fields") for n in s.get(k, [])})
        question = r.record.task.statement.split("\n\nHow to write the answer:")[0].strip().replace("\n", " ")
        answer = str(r.record.verdict.details.get("answer"))[:80]
        lines.append(f"- {r.record.task.id} | {question[:260]} | {answer!r} | {', '.join(read) or 'nothing'} | {len(_queries(steps))}")
    return "\n".join(lines)


def run_detail(runs: Sequence[BatchRun], task_id: str) -> str:
    run = next((r for r in runs if r.record.task.id == task_id), None)
    if run is None:
        raise ToolException(f"no question {task_id!r} in this batch")
    steps = read_trace(run.trace_path)
    end = next((s for s in reversed(steps) if s.get("kind") == "node" and s.get("event") == "end"), {})
    out = [f"{task_id}: {'right' if run.right else 'wrong'}", f"question: {run.record.task.statement.strip()}",
           f"final reply: {str(end.get('final', ''))[-600:]}", "queries, in order:"]
    for s in steps:
        if s.get("kind") == "tool" and s.get("name") == "sql":
            result = (s.get("result") or s.get("error") or "")[:300].replace("\n", " / ")
            out.append(f"* {str(s['args'].get('query', ''))[:700]}\n  -> {result}")
    return "\n".join(out)


class NoteArgs(BaseModel):
    target: str = Field(description="Where the note goes: 'model', a dataset name, or dataset.field or dataset.metric.")
    text: str = Field(description=f"One general rule, at most {MAX_NOTE} characters. Never a specific question's answer.")


class DatasetArgs(BaseModel):
    name: str = Field(description="lower_case name of the new dataset")
    description: str
    sql: str = Field(description="One self-contained SELECT or WITH query over the database's tables.")
    primary_key: list[str] = Field(min_length=1, description="Columns of the query that identify one row.")
    fields: list[str] = Field(min_length=1, description="The query's columns to expose, by name.")
    metrics: list[dict] = Field(default_factory=list, description="Optional: [{name, sql, description}], sql an aggregate over the fields.")


class MetricArgs(BaseModel):
    dataset: str
    name: str
    sql: str = Field(description="An aggregate over the dataset's fields, such as SUM(fee).")
    description: str


class DetailArgs(BaseModel):
    task_id: str


class LayerArgs(BaseModel):
    names: list[str] = Field(default_factory=list, description="Parts to read; empty for the outline.")


def make_improver_tools(editor: LayerEditor, runs: Sequence[BatchRun], run_query) -> list[BaseTool]:
    def batch() -> str:
        return batch_summary(runs)

    def detail(task_id: str) -> str:
        return run_detail(runs, task_id)

    def layer(names: list[str] | None = None) -> str:
        model = editor.model()
        return outline(model) if not names else describe(model, names)[0]

    return [
        StructuredTool.from_function(batch, name="batch", description="The batch just scored: which questions were wrong, "
                                     "the answers given, what was read. Never the expected answers.", handle_tool_error=True),
        StructuredTool.from_function(detail, name="run_detail", args_schema=DetailArgs, handle_tool_error=True,
                                     description="One question's run: its final reply and every query it ran, with results."),
        StructuredTool.from_function(layer, name="layer", args_schema=LayerArgs, handle_tool_error=True,
                                     description="The current layer: its outline, or named parts in full."),
        make_sql_tool(run_query),
        StructuredTool.from_function(editor.note, name="add_note", args_schema=NoteArgs, handle_tool_error=True,
                                     description="Add a rule to the layer as a note on the model, a dataset, a field or a metric. "
                                                 "Admitted only if every check still passes."),
        StructuredTool.from_function(editor.dataset, name="add_dataset", args_schema=DatasetArgs, handle_tool_error=True,
                                     description="Add a dataset defined by a query, so that agents can use a tested definition "
                                                 "instead of rebuilding it. Admitted only if it and every other check pass."),
        StructuredTool.from_function(editor.metric, name="add_metric", args_schema=MetricArgs, handle_tool_error=True,
                                     description="Add a metric to a dataset. Admitted only if it computes and every check passes."),
    ]


def improve(model, editor: LayerEditor, runs: Sequence[BatchRun], open_query, trace_path: Path,
            limits: Limits | None = None, price_in: float | None = None, price_out: float | None = None) -> dict:
    """One improver run on one scored batch. Returns what was admitted and what it cost."""
    limits = limits or Limits(model_calls=30, tool_calls=50, seconds=900.0)
    meter = Meter(limits, price_in, price_out)
    prompt = PROMPT_PATH.read_text(encoding="utf-8")
    with open_query() as run, TraceRecorder(trace_path) as trace:
        for statement in view_statements(editor.model()):
            run(statement)
        tools = make_improver_tools(editor, runs, run)
        graph, middleware = build_agent(model, tools, prompt, meter, trace)
        trace.step("node", "improver", event="start", model=_model_name(model))
        wrong = sum(not r.right for r in runs)
        run_agent(graph, f"A batch of {len(runs)} questions was just answered with the layer; {wrong} were wrong. "
                         "Start with the `batch` tool.", limits)
        trace.step("node", "improver", event="end", stopped=middleware.stopped,
                   edits=[e.__dict__ for e in editor.edits])
    return {"admitted": sum(e.admitted for e in editor.edits), "refused": sum(not e.admitted for e in editor.edits),
            "edits": [e.__dict__ for e in editor.edits], "model_calls": meter.model_calls, "usd": round(meter.usd, 6),
            "stopped": middleware.stopped}


def dumps(obj) -> str:
    return json.dumps(obj, indent=2, default=str)
