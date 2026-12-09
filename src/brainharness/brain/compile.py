"""From names to SQL: the part of the semantic layer that is code, not a model's guess.

A caller names metrics, dimensions and filters. ``compile_query`` looks each one up in the
semantic model, finds the joins that connect them, and writes one SQL statement. It refuses
what the model does not support: an unknown name, a name that fits two datasets, or a join
that would repeat rows and so inflate a sum.

Nothing here runs a query. The brain holds no connection.
"""

from __future__ import annotations

import re
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from ossie import OssieCardinality, OssieSemanticModel

from .semantic import _cardinality, _relation

OPERATORS = ("=", "!=", "<", "<=", ">", ">=", "in", "not in", "like", "is null", "is not null")


class CompileError(ValueError):
    """The request cannot be answered from the semantic model as it is written."""


@dataclass(frozen=True)
class Filter:
    field: str  # a field name, or dataset.field
    op: str
    value: Any = None


@dataclass(frozen=True)
class Compiled:
    sql: str
    base: str  # the dataset whose rows are counted
    datasets: tuple[str, ...]
    fields: tuple[str, ...]  # dataset.field
    metrics: tuple[str, ...]
    joins: tuple[str, ...]  # relationship names


def _literal(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    raise CompileError(f"a filter value must be text, a number or true/false, not {type(value).__name__}")


def _quote(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


class _Lookup:
    """The model's names, and the joins that can be followed without repeating rows."""

    def __init__(self, model: OssieSemanticModel):
        self.model = model
        self.datasets = {d.name: d for d in model.datasets}
        self.fields = {d.name: {f.name for f in d.fields or []} for d in model.datasets}
        self.dataset_metrics = {(d.name, m.name): m for d in model.datasets for m in d.metrics or []}
        self.model_metrics = {m.name: m for m in model.metrics or []}
        # to_one[a] holds (b, relationship, a's columns, b's columns): each row of a has at most one row of b.
        self.to_one: dict[str, list[tuple]] = {name: [] for name in self.datasets}
        for r in model.relationships or []:
            kind = _cardinality(r)
            if kind in (OssieCardinality.MANY_TO_ONE, OssieCardinality.ONE_TO_ONE):
                self.to_one[r.from_dataset].append((r.to, r.name, list(r.from_columns), list(r.to_columns)))
            if kind in (OssieCardinality.ONE_TO_MANY, OssieCardinality.ONE_TO_ONE):
                self.to_one[r.to].append((r.from_dataset, r.name, list(r.to_columns), list(r.from_columns)))

    def metric(self, name: str) -> tuple[str | None, Any]:
        """(dataset or None for a metric across datasets, the metric)."""
        if "." in name:
            dataset, short = name.split(".", 1)
            if (dataset, short) in self.dataset_metrics:
                return dataset, self.dataset_metrics[(dataset, short)]
            raise CompileError(f"no metric {name!r}. Known metrics: {', '.join(self.metric_names())}")
        if name in self.model_metrics:
            return None, self.model_metrics[name]
        owners = [d for (d, m) in self.dataset_metrics if m == name]
        if len(owners) == 1:
            return owners[0], self.dataset_metrics[(owners[0], name)]
        if owners:
            raise CompileError(f"metric {name!r} exists on {', '.join(owners)}. Write it as dataset.{name}.")
        raise CompileError(f"no metric {name!r}. Known metrics: {', '.join(self.metric_names())}")

    def metric_names(self) -> list[str]:
        return sorted({m for (_, m) in self.dataset_metrics} | set(self.model_metrics))

    def field(self, name: str, base: str | None) -> tuple[str, str]:
        """(dataset, field). A bare name is looked up on the base dataset first."""
        if "." in name:
            dataset, short = name.split(".", 1)
            if dataset not in self.datasets:
                raise CompileError(f"no dataset {dataset!r}. Datasets: {', '.join(self.datasets)}")
            if short not in self.fields[dataset]:
                raise CompileError(f"{dataset} has no field {short!r}. Its fields: {', '.join(sorted(self.fields[dataset]))}")
            return dataset, short
        if base and name in self.fields[base]:
            return base, name
        owners = [d for d, names in self.fields.items() if name in names]
        if len(owners) == 1:
            return owners[0], name
        if owners:
            raise CompileError(f"field {name!r} exists on {', '.join(owners)}. Write it as dataset.{name}.")
        raise CompileError(f"no field {name!r} in any dataset")

    def path(self, start: str, goal: str) -> list[tuple] | None:
        """Joins from ``start`` to ``goal`` that never repeat a row of ``start``, or None."""
        seen, queue = {start}, deque([(start, [])])
        while queue:
            here, steps = queue.popleft()
            if here == goal:
                return steps
            for there, name, here_columns, there_columns in self.to_one[here]:
                if there not in seen:
                    seen.add(there)
                    queue.append((there, steps + [(here, there, name, here_columns, there_columns)]))
        return None

    def references(self, expression: str) -> list[tuple[str, str]]:
        """Every dataset.field that an expression across datasets names."""
        found = []
        for dataset, short in re.findall(r"\b([A-Za-z_]\w*)\.([A-Za-z_]\w*)\b", expression):
            if dataset in self.datasets and short in self.fields[dataset]:
                found.append((dataset, short))
        return found


def compile_query(
    model: OssieSemanticModel,
    metrics: Sequence[str] = (),
    dimensions: Sequence[str] = (),
    filters: Sequence[Filter] = (),
    order_by: Sequence[str] = (),
    limit: int | None = None,
) -> Compiled:
    """Write the SQL for named metrics, grouped by named dimensions, over filtered rows.

    Filters apply to rows before anything is summed. ``order_by`` takes names from the
    result, each optionally followed by ``desc``.
    """
    look = _Lookup(model)
    if not metrics and not dimensions:
        raise CompileError("name at least one metric or one dimension")

    # 1. The base dataset: the one whose rows are counted.
    resolved_metrics = [(name, *look.metric(name)) for name in metrics]
    owners = {dataset for _, dataset, _ in resolved_metrics if dataset}
    if len(owners) > 1:
        raise CompileError(
            f"the metrics belong to different datasets ({', '.join(sorted(owners))}). "
            "Ask for them in separate queries.")
    needed: list[tuple[str, str]] = []  # dataset.field pairs the query reads, apart from metric bodies
    base = next(iter(owners), None)
    metric_refs = [ref for _, dataset, m in resolved_metrics if dataset is None
                   for ref in look.references(m.expression.sql)]
    dims = [look.field(name, base) for name in dimensions]
    wheres = [(look.field(f.field, base), f) for f in filters]
    needed = metric_refs + dims + [pair for pair, _ in wheres]
    if base is None:
        # No dataset metric decides it. Take the dataset from which every other one is reached.
        candidates = list(dict.fromkeys(dataset for dataset, _ in needed))
        base = next((c for c in candidates if all(look.path(c, other) is not None for other in candidates)), None)
        if base is None:
            raise CompileError(
                f"no dataset among {', '.join(candidates)} reaches the others through joins that keep one row per row")

    # 2. The joins, each followed from the "many" side to the "one" side only.
    joined: dict[str, tuple] = {}
    for dataset in dict.fromkeys(d for d, _ in needed):
        if dataset == base:
            continue
        steps = look.path(base, dataset)
        if steps is None:
            raise CompileError(
                f"the model has no join from {base} to {dataset} that keeps one row per row of {base}. "
                f"Any other join would repeat rows and inflate the metrics of {base}. "
                f"Joins that are safe from {base}: "
                f"{', '.join(name for _, name, _, _ in look.to_one[base]) or 'none'}.")
        for here, there, name, here_columns, there_columns in steps:
            joined.setdefault(there, (here, name, here_columns, there_columns))

    # 3. One row set: the base dataset's fields under their own names, joined fields as dataset.field.
    def column(dataset: str, short: str) -> str:
        return _quote(short) if dataset == base else _quote(f"{dataset}.{short}")

    carried = list(dict.fromkeys((d, f) for d, f in needed if d != base))
    select_rows = [f"{_quote(base)}.*"] + [f"{_quote(d)}.{_quote(f)} as {column(d, f)}" for d, f in carried]
    from_rows = [f"{_relation(look.datasets[base])} as {_quote(base)}"]
    for there, (here, _, here_columns, there_columns) in joined.items():
        on = " and ".join(f"{_quote(here)}.{_quote(a)} = {_quote(there)}.{_quote(b)}"
                          for a, b in zip(here_columns, there_columns))
        from_rows.append(f"left join {_relation(look.datasets[there])} as {_quote(there)} on {on}")

    # 4. The outer query.
    outputs = [column(d, f) for d, f in dims]
    for name, dataset, m in resolved_metrics:
        body = m.expression.sql
        if dataset is None:  # dataset.field in a metric across datasets becomes the row set's column
            for d, f in set(look.references(body)):
                body = re.sub(rf"\b{re.escape(d)}\.{re.escape(f)}\b", column(d, f), body)
        outputs.append(f"{body} as {_quote(name.split('.', 1)[-1])}")

    conditions = []
    for (dataset, short), f in wheres:
        op = f.op.strip().lower()
        if op not in OPERATORS:
            raise CompileError(f"unknown operator {f.op!r}. Use one of: {', '.join(OPERATORS)}")
        target = column(dataset, short)
        if op in ("is null", "is not null"):
            conditions.append(f"{target} {op}")
        elif op in ("in", "not in"):
            values = f.value if isinstance(f.value, (list, tuple)) else [f.value]
            if not values:
                raise CompileError(f"the filter on {f.field} needs at least one value")
            conditions.append(f"{target} {op} ({', '.join(_literal(v) for v in values)})")
        else:
            if isinstance(f.value, (list, tuple)):
                raise CompileError(f"the filter on {f.field} has a list of values; use the operator 'in'")
            conditions.append(f"{target} {op} {_literal(f.value)}")

    names = {column(d, f).strip('"'): column(d, f) for d, f in dims}
    names.update({short: _quote(short) for short in (name.split(".", 1)[-1] for name, _, _ in resolved_metrics)})
    for (d, f) in dims:  # a dimension may be named by its bare field name, or as dataset.field
        names.setdefault(f, column(d, f))
        names.setdefault(f"{d}.{f}", column(d, f))
    orders = []
    for item in order_by:
        words = item.strip().split()
        direction = " desc" if len(words) > 1 and words[-1].lower() == "desc" else ""
        key = words[0] if words else ""
        if key not in names:
            raise CompileError(f"cannot order by {key!r}. Order by one of: {', '.join(names)}")
        orders.append(names[key] + direction)

    lines = [
        "with rows as (",
        f"  select {', '.join(select_rows)}",
        "  from " + "\n  ".join(from_rows),
        ")",
        f"select {'distinct ' if not resolved_metrics else ''}{', '.join(outputs)}",
        "from rows",
    ]
    if conditions:
        lines.append("where " + " and ".join(conditions))
    if resolved_metrics and dims:
        lines.append("group by " + ", ".join(str(i + 1) for i in range(len(dims))))
    if orders:
        lines.append("order by " + ", ".join(orders))
    if limit is not None:
        lines.append(f"limit {int(limit)}")

    # What the query read, for the trace: named fields, and the fields inside each metric's body.
    inside = [(dataset, f) for _, dataset, m in resolved_metrics if dataset
              for f in sorted(look.fields[dataset]) if re.search(rf"\b{re.escape(f)}\b", m.expression.sql)]
    used_fields = list(dict.fromkeys(f"{d}.{f}" for d, f in needed + inside))
    return Compiled(
        sql="\n".join(lines),
        base=base,
        datasets=tuple(dict.fromkeys([base, *joined])),
        fields=tuple(used_fields),
        metrics=tuple(name.split(".", 1)[-1] for name, _, _ in resolved_metrics),
        joins=tuple(dict.fromkeys(name for _, name, _, _ in joined.values())),
    )
