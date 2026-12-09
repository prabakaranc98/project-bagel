"""The semantic part of a brain, held in the Apache Ossie format.

A semantic model says which datasets exist, what their fields and keys are, how they join,
and how each metric is computed. We read and validate it with Apache Ossie's own Python
types, so the file can be exchanged with any tool that speaks the format.

What we add is the brain's habit: nothing in the model is taken on trust. ``check_model``
tests every part of it against the data, through a query function the caller supplies. The
brain itself still holds no connection.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ossie import OssieCardinality, OssieDataset, OssieSemanticModel

from .checks import QueryFn


# Ossie lets a dataset's ``source`` be a query rather than a table. Such a dataset is defined
# by the layer itself. Version 2 of the DABstep layer carried that SQL in a non-portable
# extension instead, under this vendor name; it is still read, so that old versions load.
VIEW_VENDOR = "brainharness"


def is_query(source: str) -> bool:
    head = source.lstrip().lower()
    return head.startswith("select") or head.startswith("with") or head.startswith("(")


def source_sql(dataset: OssieDataset) -> str:
    """What to put after FROM for this dataset: a table name, or the query in brackets."""
    return f"({dataset.source.strip()}) as source" if is_query(dataset.source) else dataset.source


def _view_sql(dataset: OssieDataset) -> str | None:
    if is_query(dataset.source):
        return dataset.source.strip()
    for ext in dataset.nonportable_extensions or []:
        if ext.vendor_name == VIEW_VENDOR and ext.data.get("view_sql"):
            return str(ext.data["view_sql"]).strip()
    return None


def derived_datasets(model: OssieSemanticModel) -> list[str]:
    """The datasets that the layer defines as queries, in the order they must be created."""
    return [d.name for d in model.datasets if _view_sql(d)]


def view_statements(model: OssieSemanticModel) -> list[str]:
    """The SQL that creates the layer's own datasets as temporary views, in order.

    The brain holds no connection. The harness runs these on its connection before an
    agent uses the layer, so a database opened read-only is never changed.
    """
    return [f"create or replace temp view {view_name(d)} as\n{_view_sql(d)}" for d in model.datasets if _view_sql(d)]


def view_name(dataset: OssieDataset) -> str:
    """The name a raw query uses for a dataset the layer defines: its own name, or the
    view named in ``source`` for the older, extension-based form."""
    return dataset.name if is_query(dataset.source) else dataset.source


def load_model(path: Path | str) -> OssieSemanticModel:
    """Parse and validate one Ossie document. Raises if it does not follow the format."""
    return OssieSemanticModel.from_ossie_yaml(Path(path).read_text(encoding="utf-8"))


def context_lines(ai_context) -> list[str]:
    """The free text for agents, as lines. Ossie allows a string or an object."""
    if ai_context is None:
        return []
    if isinstance(ai_context, str):
        return [f"note: {ai_context.strip()}"]
    lines = []
    if ai_context.instructions:
        lines.append(f"note: {ai_context.instructions.strip()}")
    if ai_context.synonyms:
        lines.append(f"also called: {', '.join(ai_context.synonyms)}")
    for example in ai_context.examples or []:
        lines.append(f"example: {example}")
    return lines


COMPUTED_MARK = ("* computed in this layer from other columns, not a column of the source table: raw SQL "
                 "must write its expression, which semantic_describe shows.")


def is_column(field) -> bool:
    """True when a field is a column of its dataset's source as it stands, not an expression."""
    sql = (field.expression.sql if field.expression else "").strip()
    return sql in (field.name, f'"{field.name}"')


NOTE_CHARS = 300  # a note shown in the outline is cut here; semantic_describe gives it whole


def _short(text: str, limit: int = NOTE_CHARS) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def dataset_notes(d) -> list[str]:
    """A dataset's notes and its fields' notes, one line each: what the layer says to do with it."""
    strip = lambda line: line.removeprefix("note: ")
    out = [_short(strip(line)) for line in context_lines(d.ai_context)]
    for f in d.fields or []:
        out += [f"{f.name}: {_short(strip(line))}" for line in context_lines(getattr(f, "ai_context", None))]
    return out


def _entry(d, fields: bool) -> tuple[list[str], bool]:
    key = ", ".join(d.primary_key or []) or "no key stated"
    where = "defined in this layer, as a query; raw SQL can name it" if _view_sql(d) else d.source
    lines = [f"\n{d.name}  ({where}; key: {key})"]
    if d.description:
        lines.append(f"  {d.description.strip()}")
    computed = False
    if fields:
        names = [f.name if is_column(f) else f"{f.name}*" for f in d.fields or []]
        computed = len(names) != sum(is_column(f) for f in d.fields or [])
        lines.append("  fields: " + ", ".join(names))
    else:
        lines.append(f"  {len(d.fields or [])} fields: semantic_describe lists them")
    if d.metrics:
        lines.append("  metrics: " + ", ".join(m.name for m in d.metrics))
    lines += [f"  note: {n}" for n in dataset_notes(d)]
    return lines, computed


def outline(model: OssieSemanticModel, fields: bool = True, focus: set[str] | None = None) -> str:
    """A short map of the model: what a person or an agent reads first.

    Each dataset's notes are shown with it. On ADE-bench the notes agents wrote reached no
    first message: they could be read only through semantic_describe, one dataset at a time.
    With ``focus``, the datasets named there come first and whole, and every other dataset gets
    one line, so that a large model does not bury the few tables a ticket is about.
    A field the layer computes is marked, because an agent read such a field as a column of
    the raw table: it was the commonest SQL error on DABstep with layers v0 and v1. With
    ``fields`` off, a dataset shows how many fields it has instead, for a large model.
    """
    lines = [f"{model.name}: {(model.description or '').strip()}"]
    lines += context_lines(model.ai_context)
    computed = False
    chosen = [d for d in model.datasets if focus and d.name in focus]
    rest = [d for d in model.datasets if not (focus and d.name in focus)]
    if focus:
        lines.append("\nthe datasets the ticket names, in full:" if chosen else "\nno dataset is named in the ticket")
    for d in chosen if focus else model.datasets:
        entry, c = _entry(d, True if focus else fields)
        lines += entry
        computed = computed or c
    if focus and rest:
        lines.append("\nevery other dataset, in one line (semantic_describe gives any of them whole):")
        for d in rest:
            first = (d.description or "").strip().split(". ")[0][:140]
            notes = len(dataset_notes(d))
            lines.append(f"  {d.name} ({d.source}; key: {', '.join(d.primary_key or []) or 'none'})"
                         + (f": {first}" if first else "") + (f" [{notes} notes]" if notes else ""))
    if model.relationships:
        lines.append("\njoins")
        for r in model.relationships:
            if focus and r.from_dataset not in focus and r.to not in focus:
                continue
            pairs = " and ".join(f"{r.from_dataset}.{a} = {r.to}.{b}" for a, b in zip(r.from_columns, r.to_columns))
            lines.append(f"  {r.name}: {pairs}  ({_cardinality(r).value})")
    if model.metrics:
        lines.append("\nmetrics across datasets: " + ", ".join(m.name for m in model.metrics))
    if computed:
        lines.append("\n" + COMPUTED_MARK)
    return "\n".join(lines)


@dataclass(frozen=True)
class SemanticCheck:
    kind: str  # dataset, field, key, metric, join
    name: str
    passed: bool | None  # None: not checked, with the reason in detail
    detail: str = ""


def _cardinality(relationship) -> OssieCardinality:
    return relationship.cardinality or OssieCardinality.MANY_TO_ONE


def _relation(dataset: OssieDataset) -> str:
    """The dataset as a relation whose columns are its declared fields."""
    columns = ", ".join(f'{f.expression.sql} as "{f.name}"' for f in dataset.fields or [])
    return f"(select {columns} from {source_sql(dataset)})"


def _try(run_query: QueryFn, sql: str) -> tuple[list | None, str]:
    try:
        return list(run_query(sql)), ""
    except Exception as exc:
        return None, f"{type(exc).__name__}: {str(exc).splitlines()[0]}"


def _unique(run_query: QueryFn, relation: str, columns: list[str]) -> tuple[bool | None, str]:
    cols = ", ".join(f'"{c}"' for c in columns)
    rows, error = _try(run_query, f"select count(*) from (select {cols} from {relation} group by {cols} having count(*) > 1)")
    if rows is None:
        return False, error
    nulls, error = _try(run_query, f"select count(*) from {relation} where " + " or ".join(f'"{c}" is null' for c in columns))
    if nulls is None:
        return False, error
    repeated, missing = rows[0][0], nulls[0][0]
    if repeated or missing:
        return False, f"{repeated} repeated values, {missing} rows with a missing value"
    return True, ""


def check_model(model: OssieSemanticModel, run_query: QueryFn) -> list[SemanticCheck]:
    """Test every part of a semantic model against the data.

    A dataset must be readable. A field's expression must run. A key must be unique and
    present. A metric must compute. A join must leave no row without a match, and its
    "one" side must be unique.
    """
    out: list[SemanticCheck] = []
    by_name = {d.name: d for d in model.datasets}
    usable: set[str] = set()

    for d in model.datasets:
        rows, error = _try(run_query, f"select 1 from {source_sql(d)} limit 0")
        out.append(SemanticCheck("dataset", d.name, rows is not None, error))
        if rows is None:
            continue
        fields_ok = True
        for f in d.fields or []:
            rows, error = _try(run_query, f"select {f.expression.sql} from {source_sql(d)} limit 0")
            out.append(SemanticCheck("field", f"{d.name}.{f.name}", rows is not None, error))
            fields_ok = fields_ok and rows is not None
        if not fields_ok:
            continue
        usable.add(d.name)
        relation = _relation(d)
        for label, key in [("primary key", d.primary_key)] + [("unique key", k) for k in d.unique_keys or []]:
            if key:
                passed, detail = _unique(run_query, relation, list(key))
                out.append(SemanticCheck("key", f"{d.name} {label} ({', '.join(key)})", passed, detail))
        for m in d.metrics or []:
            rows, error = _try(run_query, f"select {m.expression.sql} from {relation}")
            detail = error if rows is None else f"= {rows[0][0]}"
            out.append(SemanticCheck("metric", f"{d.name}.{m.name}", rows is not None, detail))

    for r in model.relationships or []:
        if r.from_dataset not in usable or r.to not in usable:
            out.append(SemanticCheck("join", r.name, None, "one of its datasets could not be read"))
            continue
        child, parent = _relation(by_name[r.from_dataset]), _relation(by_name[r.to])
        on = " and ".join(f'c."{a}" = p."{b}"' for a, b in zip(r.from_columns, r.to_columns))
        present = " and ".join(f'c."{a}" is not null' for a in r.from_columns)
        rows, error = _try(run_query, f'select count(*) from {child} c left join {parent} p on {on} '
                                      f'where {present} and p."{r.to_columns[0]}" is null')
        if rows is None:
            out.append(SemanticCheck("join", r.name, False, error))
            continue
        problems = [f"{rows[0][0]} rows of {r.from_dataset} have no match in {r.to}"] if rows[0][0] else []
        kind = _cardinality(r)
        if kind in (OssieCardinality.MANY_TO_ONE, OssieCardinality.ONE_TO_ONE):
            passed, detail = _unique(run_query, parent, list(r.to_columns))
            if not passed:
                problems.append(f"{r.to} is not unique on ({', '.join(r.to_columns)}): {detail}")
        if kind in (OssieCardinality.ONE_TO_MANY, OssieCardinality.ONE_TO_ONE):
            passed, detail = _unique(run_query, child, list(r.from_columns))
            if not passed:
                problems.append(f"{r.from_dataset} is not unique on ({', '.join(r.from_columns)}): {detail}")
        out.append(SemanticCheck("join", r.name, not problems, "; ".join(problems)))

    # A metric across datasets is checked the way it is used: compiled, then run.
    from .compile import CompileError, compile_query

    for m in model.metrics or []:
        try:
            compiled = compile_query(model, metrics=[m.name])
        except CompileError as exc:
            out.append(SemanticCheck("metric", m.name, False, f"does not compile: {exc}"))
            continue
        if not set(compiled.datasets) <= usable:
            out.append(SemanticCheck("metric", m.name, None, "one of its datasets could not be read"))
            continue
        rows, error = _try(run_query, compiled.sql)
        detail = error if rows is None else f"= {rows[0][0]}"
        out.append(SemanticCheck("metric", m.name, rows is not None, detail))
    return out
