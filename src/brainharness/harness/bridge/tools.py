"""The tools through which a model uses a semantic layer.

    semantic_describe   read named parts of the model: a dataset, a metric, a field
    semantic_query      name metrics, dimensions and filters; code writes and runs the SQL

The outline of the model goes into the first message (``brain.semantic.outline``), so it
needs no tool. Raw ``sql`` stays available for what the layer does not cover.

Each call writes one step to the trace that says which datasets, fields, metrics and joins
it touched. That is how we later tell whether an answer came through the layer.
"""

from __future__ import annotations

from typing import Literal

from langchain_core.tools import BaseTool, StructuredTool, ToolException
from ossie import OssieSemanticModel
from pydantic import BaseModel, Field

from ...brain.checks import QueryFn
from ...brain.compile import CompileError, Filter, _Lookup, compile_query
from ...brain.semantic import _cardinality, context_lines, outline
from ..kit.tools import format_rows
from ..trace import TraceRecorder

DESCRIBE_DESCRIPTION = (
    "Read parts of the semantic model. Give dataset names, metric names, or fields written "
    "dataset.field; the model's own name gives its outline. A dataset comes back with its key, its notes, every field with its type "
    "and meaning, its metrics and its joins. A metric comes back with its definition. "
    "Keys, joins, fields and metrics in the model are tested against the data. Notes are not."
)

QUERY_DESCRIPTION = (
    "Answer a question from the semantic model without writing SQL. Name the metrics to "
    "compute, the dimensions to group by, and the filters. Code looks the names up, adds "
    "only joins that cannot repeat rows, writes the SQL, runs it and returns the rows with "
    "the SQL it ran. Filters apply to rows before anything is summed. With dimensions and "
    "no metric it returns the distinct values. It refuses a name the model does not have, "
    "and a join the model does not declare; use `sql` for those. At most {max_rows} rows are shown."
)


COMPILE_DESCRIPTION = (
    "Get the SQL for a question the semantic model can answer, without running it, so that "
    "you can put it in a script. Takes the same arguments as `semantic_query`. The SQL uses "
    "the model's definitions and only joins that cannot repeat rows. It runs as it is on the "
    "database (DuckDB)."
)


class DescribeArgs(BaseModel):
    names: list[str] = Field(min_length=1, description="Dataset names, metric names, or dataset.field.")


class FilterArg(BaseModel):
    field: str = Field(description="A field name, or dataset.field.")
    op: Literal["=", "!=", "<", "<=", ">", ">=", "in", "not in", "like", "is null", "is not null"]
    value: str | int | float | bool | list[str | int | float] | None = Field(
        default=None, description="The value to compare with. A list for 'in' and 'not in'. Nothing for the null tests.")


class QueryArgs(BaseModel):
    metrics: list[str] = Field(default_factory=list, description="Metric names from the model.")
    dimensions: list[str] = Field(default_factory=list, description="Fields to group by: a field name, or dataset.field.")
    filters: list[FilterArg] = Field(default_factory=list, description="Conditions on rows. All must hold.")
    order_by: list[str] = Field(default_factory=list, description="Result columns to sort by; add ' desc' for descending.")
    limit: int | None = Field(default=None, ge=1, description="Keep only this many rows of the result.")


def _describe_field(dataset: str, f) -> list[str]:
    kind = f.datatype.value if f.datatype else "type not stated"
    head = f"  {dataset}.{f.name} ({kind})"
    if f.expression.sql.strip() != f.name:
        head += f" = {f.expression.sql.strip()}"
    if f.description:
        head += f": {f.description.strip()}"
    return [head] + [f"    {line}" for line in context_lines(f.ai_context)]


def _describe_metric(owner: str | None, m) -> list[str]:
    where = f"on {owner}" if owner else "across datasets"
    lines = [f"metric {m.name} ({where}) = {m.expression.sql.strip()}"]
    if m.description:
        lines.append(f"  {m.description.strip()}")
    return lines + [f"  {line}" for line in context_lines(m.ai_context)]


def _is_query(source: str) -> bool:
    from ...brain.semantic import is_query

    return is_query(source)


def describe(model: OssieSemanticModel, names: list[str]) -> tuple[str, dict[str, list[str]]]:
    """Text for the named parts, and what was read: datasets, fields, metrics."""
    look = _Lookup(model)
    out: list[str] = []
    read = {"datasets": [], "fields": [], "metrics": [], "unknown": []}
    by_source = {}
    for d in look.datasets.values():
        if isinstance(d.source, str) and not _is_query(d.source):
            by_source[d.source.lower()] = d.name
            by_source.setdefault(d.source.lower().rsplit(".", 1)[-1], d.name)
    for raw in names:
        name = raw.strip()
        if name not in look.datasets and name.lower() in by_source:  # a table's own name, with or without its schema
            name = by_source[name.lower()]
        if name == model.name:  # the whole model: its note and its map
            read["datasets"] += [d for d in look.datasets if d not in read["datasets"]]
            out.append(outline(model))
            continue
        if name in look.datasets:
            d = look.datasets[name]
            read["datasets"].append(name)
            key = ", ".join(d.primary_key or []) or "none stated"
            from ...brain.semantic import _view_sql

            table = f"defined in this layer; raw SQL can name it {name}" if _view_sql(d) else f"table {d.source}"
            out.append(f"dataset {name} ({table}; key: {key})")
            if d.description:
                out.append(f"  {d.description.strip()}")
            out += [f"  {line}" for line in context_lines(d.ai_context)]
            for f in d.fields or []:
                out += _describe_field(name, f)
            for m in d.metrics or []:
                out += ["  " + line for line in _describe_metric(name, m)]
            for r in model.relationships or []:
                if name in (r.from_dataset, r.to):
                    pairs = " and ".join(f"{r.from_dataset}.{a} = {r.to}.{b}" for a, b in zip(r.from_columns, r.to_columns))
                    out.append(f"  join {r.name}: {pairs} ({_cardinality(r).value})")
            continue
        try:
            owner, m = look.metric(name)
        except CompileError:
            owner, m = None, None
        if m is not None:
            read["metrics"].append(m.name)
            out += _describe_metric(owner, m)
            continue
        try:
            dataset, short = look.field(name, None)
        except CompileError as exc:
            read["unknown"].append(name)
            out.append(f"{name}: not in the model ({exc})")
            continue
        read["fields"].append(f"{dataset}.{short}")
        out += _describe_field(dataset, next(f for f in look.datasets[dataset].fields if f.name == short))
    return "\n".join(out), read


def make_semantic_tools(
    model: OssieSemanticModel, run_query: QueryFn, trace: TraceRecorder | None = None,
    max_rows: int = 40, compiled: bool = True, with_sql: bool = False,
) -> list[BaseTool]:
    """``semantic_describe``; ``semantic_query`` when ``compiled`` is true; and with
    ``with_sql`` also ``semantic_compile``, for an agent that writes code and needs the SQL itself."""

    def note(name: str, **fields) -> None:
        if trace:
            trace.step("brain", name, **fields)

    def semantic_describe(names: list[str]) -> str:
        text, read = describe(model, names)
        note("semantic_describe", action="describe", **read)
        return text

    def semantic_query(metrics: list[str] | None = None, dimensions: list[str] | None = None,
                       filters: list[FilterArg] | None = None, order_by: list[str] | None = None,
                       limit: int | None = None) -> str:
        wanted = [Filter(f.field, f.op, f.value) if isinstance(f, FilterArg) else Filter(**f) for f in filters or []]
        try:
            plan = compile_query(model, metrics or [], dimensions or [], wanted, order_by or [], limit)
        except CompileError as exc:
            note("semantic_query", action="refused", reason=str(exc), metrics=metrics or [], dimensions=dimensions or [])
            raise ToolException(f"refused: {exc}") from None
        try:
            table = getattr(run_query, "table", None)
            if table is not None:
                columns, rows, more = table(plan.sql, max_rows)
            else:
                fetched = list(run_query(plan.sql))
                columns, rows, more = [], fetched[:max_rows], len(fetched) > max_rows
        except Exception as exc:
            note("semantic_query", action="failed", error=f"{type(exc).__name__}: {exc}", sql=plan.sql)
            raise ToolException(f"the compiled query did not run: {type(exc).__name__}: {exc}") from None
        note("semantic_query", action="query", datasets=list(plan.datasets), fields=list(plan.fields),
             metrics=list(plan.metrics), joins=list(plan.joins), sql=plan.sql, rows=len(rows))
        # The outer query is what a reader needs to check the answer; the row set above it is boilerplate.
        outer = plan.sql.split("\n)\n", 1)[-1]
        joins = f" joined through {', '.join(plan.joins)}" if plan.joins else ""
        return f"{format_rows(columns, rows, more)}\ncompiled from {plan.base}{joins}:\n{outer}"

    def semantic_compile(metrics: list[str] | None = None, dimensions: list[str] | None = None,
                         filters: list[FilterArg] | None = None, order_by: list[str] | None = None,
                         limit: int | None = None) -> str:
        wanted = [Filter(f.field, f.op, f.value) if isinstance(f, FilterArg) else Filter(**f) for f in filters or []]
        try:
            plan = compile_query(model, metrics or [], dimensions or [], wanted, order_by or [], limit)
        except CompileError as exc:
            note("semantic_compile", action="refused", reason=str(exc), metrics=metrics or [], dimensions=dimensions or [])
            raise ToolException(f"refused: {exc}") from None
        note("semantic_compile", action="compile", datasets=list(plan.datasets), fields=list(plan.fields),
             metrics=list(plan.metrics), joins=list(plan.joins), sql=plan.sql)
        return plan.sql

    tools = [StructuredTool.from_function(
        semantic_describe, name="semantic_describe", description=DESCRIBE_DESCRIPTION,
        args_schema=DescribeArgs, handle_tool_error=True,
    )]
    if compiled:
        tools.append(StructuredTool.from_function(
            semantic_query, name="semantic_query", description=QUERY_DESCRIPTION.format(max_rows=max_rows),
            args_schema=QueryArgs, handle_tool_error=True,
        ))
    if compiled and with_sql:
        tools.append(StructuredTool.from_function(
            semantic_compile, name="semantic_compile", description=COMPILE_DESCRIPTION,
            args_schema=QueryArgs, handle_tool_error=True,
        ))
    return tools
