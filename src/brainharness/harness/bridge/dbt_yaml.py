"""Write an Apache Ossie semantic layer as dbt semantic models and metrics.

The Ossie layer stays the source. We write its dbt form beside a dbt project, so that
MetricFlow can check it and answer queries from it:

    _ossie_semantic.yml          semantic models, metrics, and the time spine's model config
    metricflow_time_spine.sql    a DuckDB day spine; dbt 1.10 asks for one as soon as
                                 there are semantic models

``emit`` returns the two texts and a report of what was kept, renamed and skipped, and why.
It writes no file, runs no SQL and calls no model. From the project it reads only the
names of the model files.

ADE-bench pins dbt-core 1.10, so the form is dbt's *legacy* spec: top-level
``semantic_models:`` with measures, and top-level ``metrics:`` that point at them. Spec
source: dbt Labs' agent skill ``building-dbt-semantic-layer`` (github.com/dbt-labs/
dbt-agent-skills, Apache-2.0, commit f8d7828 of 2026-07-15): ``references/legacy-spec.md``,
``best-practices.md`` and ``time-spine.md``, read 2026-12-09.

The rules. They are the choices the reference converter (``ossie-dbt ossie-to-msi``) does
not make, and MetricFlow needs them:

* a dataset becomes a semantic model only if it is a dbt model of the project, because a
  semantic model points at its table through ``ref()``;
* entity names come from keys and relationships, one name per concept, singular as dbt
  asks (``order``, with ``expr: order_id``): a key ``customer_id`` gives ``customer``, a
  generic key such as ``ID`` gives the dataset's name in the singular, and a foreign key
  takes the name of the entity it points to;
* a dataset without a single-column key gets ``primary_entity: <name>_row``;
* dimension names are unique per primary entity and keep one type across the project;
* a metric ``AGG(x)`` becomes a measure and a simple metric; ``AGG(x) / AGG(y)`` becomes a
  ratio of two simple metrics; every metric gets a label and a description, as dbt asks;
* a count is written as dbt counts: ``sum`` of ``1`` for ``COUNT(*)``, ``sum`` of a 0/1 case
  for ``COUNT(x)``; the legacy spec lists no ``count`` aggregation;
* ``extended_metadata.default_aggregation`` (sum, avg, ...) becomes a measure and a metric;
  ``none`` stays a dimension and is recorded in meta;
* ``ai_context`` and ``default_aggregation`` go to ``config.meta``; dbt has no slot for them;
* a description holding Jinja is wrapped in ``{% raw %}``, because dbt renders descriptions;
  so is any label or meta text, for the same reason;
* ``extras``, what our builder would add, can give ``agg_time_dimension``, measures and
  ``non_additive_dimension``.

Metric SQL is read by a narrow classifier, not a SQL parser. It takes one aggregate over
the whole expression, ``AGG(x)``, ``AGG(DISTINCT x)`` (count only) or ``COUNT(*)``, where AGG
is sum, avg, min, max, median or count and x is a column or a row-level expression with no
aggregate inside; and one ratio of two of those, ``AGG(x) / AGG(y)``, the denominator
possibly in ``NULLIF(..., 0)``. Anything else (FILTER, OVER, ROUND around a ratio, arithmetic
between aggregates) is skipped, with the reason in the report.

The extras, keyed by the Ossie dataset name::

    datasets:
      mom_agg_reviews:
        agg_time_dimension: AGGREGATION_DATE        # a field name or a dimension name
        measures:                                   # measures written as dbt has them
          - {name: review_totals_latest, agg: sum, expr: REVIEW_TOTALS,
             non_additive_dimension: {name: AGGREGATION_DATE, window_choice: max}}
        non_additive:                               # for a measure the layer already makes
          mom_agg_reviews_review_totals_sum: {name: AGGREGATION_DATE, window_choice: max}

The time spine follows ``time-spine.md``: a day model declared under ``models:`` with
``time_spine.standard_granularity_column``. We keep MetricFlow's older name for it,
``metricflow_time_spine``, and write the dates with DuckDB's ``range``, from 1950, because our
projects hold history older than the guide's five years.

Made into a module from ``runs/dbt-bridge-prototype/ossie_to_dbt_yaml.py`` (2026-12-09),
without sqlglot. Imports only the standard library and PyYAML, so the file can be copied
alone.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

SEMANTIC_FILE = "_ossie_semantic.yml"
SPINE_FILE = "metricflow_time_spine.sql"
SPINE_MODEL = "metricflow_time_spine"
SPINE_SQL = (
    "{{ config(materialized='table') }}\n"
    "select cast(range as date) as date_day\n"
    "from range(date '1950-01-01', date '2036-01-01', interval 1 day)\n"
)

RESERVED = {"nanosecond", "microsecond", "millisecond", "second", "minute", "hour", "day", "week",
            "month", "quarter", "year", "metric_time"}
GENERIC_KEYS = {"id", "key", "pk", "uuid", "index"}
LAYER_PREFIX = re.compile(r"^(raw|src|stg|int|dim|fct|fact)_")
KEY_SUFFIX = re.compile(r"_(id|key|pk|uuid)$")
TIME_TYPES = {"Date", "DateTime", "DateTimeTz"}
# SQL aggregate, or Ossie default_aggregation -> MetricFlow agg. A count is a sum (see _count).
# Ossie's stddev and variance have no MetricFlow aggregation.
AGGREGATES = {"sum": "sum", "avg": "average", "min": "min", "max": "max", "median": "median", "count": "sum"}
DEFAULT_AGG = {**AGGREGATES, "count_distinct": "count_distinct"}
DESCRIPTION_LIMIT = 2000


@dataclass
class Emitted:
    """What ``emit`` wrote: file name -> text, and a report of what was kept, renamed and skipped."""

    files: dict[str, str]
    report: dict


# ---------------------------------------------------------------- the metric classifier


class Unsupported(ValueError):
    """A metric's SQL is not a form we write as a measure. The message says why."""


@dataclass(frozen=True)
class Aggregate:
    agg: str   # MetricFlow's name: sum, average, min, max, median, count, count_distinct
    expr: str  # the row-level SQL the aggregate runs over


@dataclass(frozen=True)
class Ratio:
    numerator: Aggregate
    denominator: Aggregate


_IDENT = r'(?:[A-Za-z_][A-Za-z0-9_$]*|"(?:[^"]|"")+")'
_COLUMN = re.compile(rf"\s*({_IDENT}(?:\s*\.\s*{_IDENT})*)\s*")
_CALL = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(")
_INNER_AGGREGATE = re.compile(
    r"\b(sum|avg|min|max|median|count|mode|stddev\w*|var\w*|quantile\w*|percentile\w*|array_agg|"
    r"string_agg|list|first|last|any_value|arg_max|arg_min|bool_and|bool_or)\s*\(", re.IGNORECASE)
# A qualified name on the masked text: quoted identifiers are blanked to '"   "'.
_QUALIFIED = re.compile(r'(?:\b[A-Za-z_][A-Za-z0-9_$]*|"\s*")\s*\.\s*(?:[A-Za-z_"])')


def _mask(sql: str) -> str:
    """The SQL with the inside of every quoted string and identifier blanked, same length."""
    out, quote = [], None
    for ch in sql:
        if quote:
            out.append(ch if ch == quote else " ")
            if ch == quote:
                quote = None
        else:
            out.append(ch)
            if ch in ("'", '"'):
                quote = ch
    if quote:
        raise Unsupported("an unclosed quote")
    return "".join(out)


def _closing(masked: str, open_at: int) -> int:
    depth = 0
    for i in range(open_at, len(masked)):
        if masked[i] == "(":
            depth += 1
        elif masked[i] == ")":
            depth -= 1
            if depth == 0:
                return i
    raise Unsupported("unbalanced parentheses")


def _top_level(masked: str, char: str) -> list[int]:
    depth, hits = 0, []
    for i, ch in enumerate(masked):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == char and depth == 0:
            hits.append(i)
    return hits


def _unwrap(sql: str) -> str:
    """Drop parentheses around the whole expression."""
    s = sql.strip()
    while s.startswith("(") and _closing(_mask(s), 0) == len(s) - 1:
        s = s[1:-1].strip()
    return s


def _call(sql: str) -> tuple[str, str, str] | None:
    """``name(args) rest`` -> (name in lower case, args, rest), for a call at the start."""
    m = _CALL.match(sql)
    if not m:
        return None
    close = _closing(_mask(sql), m.end() - 1)
    return m.group(1).lower(), sql[m.end():close], sql[close + 1:].strip()


def _aggregate(sql: str) -> Aggregate:
    s = _unwrap(sql)
    call = _call(s)
    if call is None:
        raise Unsupported("not a single aggregate call")
    name, inner, rest = call
    if rest:
        word = rest.split()[0].lower()
        why = {"filter": "a FILTER clause", "over": "a window (OVER)"}.get(word, "more SQL after the aggregate")
        raise Unsupported(f"{why}; MetricFlow measures take one aggregate over the whole expression")
    if name not in AGGREGATES:
        raise Unsupported(f"{name}() is not an aggregate we write as a measure")
    inner = inner.strip()
    distinct = re.match(r"distinct\b", inner, re.IGNORECASE)
    if distinct:
        if name != "count":
            raise Unsupported(f"{name}(DISTINCT ...) has no MetricFlow aggregation")
        inner = inner[distinct.end():].strip()
    if inner == "*":
        if name == "count" and not distinct:
            return Aggregate("sum", "1")
        raise Unsupported(f"{name}(*) is not an aggregate we write")
    if not inner:
        raise Unsupported(f"{name}() with no argument")
    masked = _mask(inner)
    if _top_level(masked, ","):
        raise Unsupported(f"{name}() with more than one argument")
    if _INNER_AGGREGATE.search(masked):
        raise Unsupported("an aggregate inside an aggregate")
    if re.search(r"\b(select|over|filter)\b", masked, re.IGNORECASE):
        raise Unsupported("a subquery, window or filter inside the aggregate")
    column = _COLUMN.fullmatch(inner)
    if column:  # a bare column: drop any table qualifier, MetricFlow reads one table
        expr = re.findall(_IDENT, column.group(1))[-1]
    elif _QUALIFIED.search(masked):
        raise Unsupported("a table-qualified name inside an expression")
    else:
        expr = inner
    if distinct:
        return Aggregate("count_distinct", expr)
    return Aggregate("sum", _count(expr)) if name == "count" else Aggregate(AGGREGATES[name], expr)


def _count(expr: str) -> str:
    """COUNT(x) as dbt writes a count: the sum of a 0/1 flag."""
    return f"case when {expr} is not null then 1 else 0 end"


def _nullif_zero(sql: str) -> str:
    """``NULLIF(x, 0)`` -> ``x``; MetricFlow guards a ratio's denominator itself."""
    call = _call(sql)
    if call and call[0] == "nullif" and not call[2]:
        commas = _top_level(_mask(call[1]), ",")
        if len(commas) == 1 and call[1][commas[0] + 1:].strip() in {"0", "0.0"}:
            return call[1][:commas[0]]
    return sql


def classify(sql: str) -> Aggregate | Ratio:
    """Read a metric's SQL as one aggregate or a ratio of two. Raises ``Unsupported`` with the reason."""
    s = _unwrap(sql or "")
    if not s:
        raise Unsupported("no SQL")
    masked = _mask(s)
    if "--" in masked or "/*" in masked:
        raise Unsupported("a comment in the SQL")
    slashes = _top_level(masked, "/")
    if len(slashes) > 1:
        raise Unsupported("more than one division")
    if slashes:
        num, den = s[:slashes[0]], _nullif_zero(_unwrap(s[slashes[0] + 1:]))
        try:
            return Ratio(_aggregate(num), _aggregate(den))
        except Unsupported as exc:
            raise Unsupported(f"a division whose sides are not single aggregates: {exc}") from None
    return _aggregate(s)


# ---------------------------------------------------------------- names


def norm(name: str) -> str:
    """A MetricFlow name: lower case, letters, digits and single underscores, starting with a letter."""
    n = re.sub(r"[^a-z0-9_]", "_", name.lower())
    n = re.sub(r"_+", "_", n).strip("_")
    if not n or not n[0].isalpha():
        n = "c_" + n
    return n


def _not_reserved(n: str) -> str:
    return n + "_key" if n in RESERVED else n


def _singular(word: str) -> str:
    """customers -> customer, categories -> category, addresses -> address; status stays."""
    for plural, single in (("ies", "y"), ("sses", "ss"), ("xes", "x"), ("ches", "ch"), ("shes", "sh")):
        if word.endswith(plural):
            return word[: -len(plural)] + single
    return word[:-1] if word.endswith("s") and not word.endswith(("ss", "us", "is")) else word


def _concept(column: str) -> str:
    """A key column -> the entity it names, as dbt names entities: customer_id -> customer."""
    n = norm(column)
    return _not_reserved(KEY_SUFFIX.sub("", n) or n)


def _key_entity(column: str, model: str) -> tuple[str, str]:
    """(entity name, the column name another table would carry) for a model's single-column key.

    A generic key (``id``) names the model's concept, and another table would carry
    ``<model>_id``, as the prototype matched it.
    """
    n = norm(column)
    if n in GENERIC_KEYS:
        stem = norm(LAYER_PREFIX.sub("", norm(model)))
        return _not_reserved(_singular(stem)), f"{stem}_id"
    return _concept(column), _not_reserved(n)


def _escape_jinja(obj, key: str = ""):
    """dbt renders Jinja in descriptions, labels and meta; our layers quote ``{{ ref(...) }}`` as advice.

    So a text holding Jinja is wrapped in ``{% raw %}``. SQL (``expr``) and ``model`` are left
    as written. dbt 1.10.11 stops on ``{{ ref(...) }}`` inside ``config.meta``; we checked.
    """
    if isinstance(obj, dict):
        return {k: _escape_jinja(v, k) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_escape_jinja(x, key) for x in obj]
    if isinstance(obj, str) and key not in ("expr", "model") and re.search(r"\{[{%#]", obj):
        return f"{{% raw %}}{obj}{{% endraw %}}"
    return obj


def project_models(project: Path) -> dict[str, str]:
    """Names of the dbt models a project can ``ref()``, by lower-case name: its own and its packages'."""
    project = Path(project)
    paths = ["models"]
    config = project / "dbt_project.yml"
    if config.exists():
        try:
            paths = (yaml.safe_load(config.read_text(encoding="utf-8")) or {}).get("model-paths") or paths
        except yaml.YAMLError:
            pass
    files = [p for d in paths for p in (project / d).rglob("*.sql")]
    files += list(project.glob("dbt_packages/*/models/**/*.sql"))
    return {p.stem.lower(): p.stem for p in sorted(files)}


# ---------------------------------------------------------------- the emitter


class _Report:
    def __init__(self) -> None:
        self.kept: list[dict] = []
        self.renamed: list[dict] = []
        self.skipped: list[dict] = []

    def keep(self, kind: str, name: str, why: str) -> None:
        self.kept.append({"kind": kind, "name": name, "why": why})

    def rename(self, kind: str, name: str, to: str, why: str) -> None:
        self.renamed.append({"kind": kind, "name": name, "to": to, "why": why})

    def skip(self, kind: str, name: str, why: str) -> None:
        self.skipped.append({"kind": kind, "name": name, "why": why})


def _rank(model: str) -> int:
    """Marts first, so they own the plain names; staging and raw last."""
    if model.lower().startswith(("fct", "fact", "dim")):
        return 0
    return 2 if model.lower().startswith(("src", "stg", "raw")) else 1


def _datasets_on_models(doc: dict, models: dict[str, str], rep: _Report) -> list[tuple[dict, str]]:
    keep, seen = [], {}
    for ds in doc.get("datasets") or []:
        table = str(ds.get("source") or ds["name"]).split(".")[-1].strip('"`')
        model = models.get(table.lower())
        if model is None:
            rep.skip("dataset", ds["name"], f"{table} is not a dbt model of the project; a semantic model needs ref()")
        elif model in seen:
            rep.skip("dataset", ds["name"], f"dataset {seen[model]} already stands for the dbt model {model}")
        else:
            seen[model] = ds["name"]
            keep.append((ds, model))
    keep.sort(key=lambda t: (_rank(t[1]), t[1]))
    return keep


@dataclass
class _Entities:
    primary: dict[str, str]             # dataset -> entity, for a single-column key
    foreign: dict[str, dict[str, str]]  # dataset -> field -> entity it points to
    unique: dict[str, dict[str, str]]   # dataset -> unique field -> entity
    by_column: dict[str, str]           # a column name, normalized, that points at an entity
    names: set[str]


def _entities(doc: dict, keep: list[tuple[dict, str]], rep: _Report) -> _Entities:
    primary: dict[str, str] = {}
    by_column: dict[str, str] = {}
    for ds, model in keep:
        pk = ds.get("primary_key") or []
        if len(pk) == 1:
            primary[ds["name"]], column = _key_entity(pk[0], model)
            by_column.setdefault(column, primary[ds["name"]])
    by_name = {ds["name"]: ds for ds, _ in keep}
    foreign: dict[str, dict[str, str]] = {name: {} for name in by_name}
    unique: dict[str, dict[str, str]] = {name: {} for name in by_name}
    for r in doc.get("relationships") or []:
        if len(r.get("from_columns") or []) != 1 or len(r.get("to_columns") or []) != 1:
            rep.skip("relationship", r["name"], "a composite join; an entity is one column")
            continue
        target = by_name.get(r["to"])
        if target is None or r["from"] not in by_name:
            rep.skip("relationship", r["name"], "one end is not a semantic model")
            continue
        to_col = r["to_columns"][0]
        if (target.get("primary_key") or []) == [to_col]:
            entity = primary[r["to"]]
        elif [to_col] in (target.get("unique_keys") or []):
            entity = unique[r["to"]].setdefault(to_col, _concept(to_col))
            by_column.setdefault(_not_reserved(norm(to_col)), entity)
        else:
            rep.skip("relationship", r["name"], f"{r['to']}.{to_col} is not a single-column key")
            continue
        foreign[r["from"]][r["from_columns"][0]] = entity
    names = set(primary.values()) | {e for d in foreign.values() for e in d.values()}
    return _Entities(primary, foreign, unique, by_column, names)


class _Names:
    """Bookkeeping across the project: dimension types and owners, and measure and metric names."""

    def __init__(self) -> None:
        self.dimension_type: dict[str, str] = {}
        self.under_entity: set[tuple[str, str]] = set()
        self.taken: set[str] = set()  # measures and metrics share MetricFlow's global namespace

    def global_name(self, name: str, model: str, kind: str, rep: _Report) -> str:
        if name in self.taken:
            new = f"{model}_{name}"
            rep.rename(kind, f"{model}.{name}", new, "the name is taken elsewhere in the project")
            name = new
        self.taken.add(name)
        return name


def _dimension_name(col: str, kind: str, model: str, primary: str, ents: _Entities, names: _Names,
                    rep: _Report) -> str:
    dname = norm(col)
    why = ("a reserved time word" if dname in RESERVED
           else "an entity has this name" if dname in ents.names
           else f"a {names.dimension_type[dname]} dimension elsewhere has this name"
           if names.dimension_type.get(dname, kind) != kind
           else f"another model with primary entity {primary} has this dimension"
           if (primary, dname) in names.under_entity else None)
    if why:
        new = f"{model}_{dname}"
        rep.rename("dimension", f"{model}.{col}", new, why)
        dname = new
    names.dimension_type[dname] = kind
    names.under_entity.add((primary, dname))
    return dname


def _metric_measures(ds: dict, rep: _Report) -> tuple[list[dict], list[dict]]:
    """The dataset's own metrics as measures, and the ratios among them."""
    measures, ratios = [], []
    for m in ds.get("metrics") or []:
        sql = (m.get("expression") or {}).get("sql") or ""
        try:
            parsed = classify(sql)
        except Unsupported as exc:
            rep.skip("metric", f"{ds['name']}.{m['name']}", f"{exc}: {sql.strip()}")
            continue
        name = norm(m["name"])
        if isinstance(parsed, Aggregate):
            mz = {"name": name, "agg": parsed.agg, "expr": parsed.expr, "description": m.get("description") or "",
                  "_label": m.get("display_name") or m["name"], "_why": f"metric {m['name']}: {parsed.agg} of {parsed.expr}"}
            if m.get("ai_context"):
                mz["_meta"] = {"ai_context": m["ai_context"]}
            measures.append(mz)
            continue
        parts = []
        for suffix, part in (("numerator", parsed.numerator), ("denominator", parsed.denominator)):
            parts.append({"name": f"{name}_{suffix}", "agg": part.agg, "expr": part.expr,
                          "_label": f"{m['name']} {suffix}", "_why": f"the {suffix} of ratio {m['name']}: {part.agg} of {part.expr}"})
        measures.extend(parts)
        ratios.append({"name": name, "label": m.get("display_name") or m["name"],
                       "description": m.get("description") or "", "num": parts[0], "den": parts[1],
                       "why": f"metric {m['name']}: a ratio of two simple metrics"})
    return measures, ratios


def _resolve(given: str, dims: dict[str, str]) -> str | None:
    """A field name or a dimension name -> the dimension name we wrote."""
    return dims.get(given.lower()) or (norm(given) if norm(given) in dims.values() else None)


def _semantic_model(ds: dict, model: str, ents: _Entities, names: _Names, ext: dict, row_counts: bool,
                    rep: _Report) -> tuple[dict, list[dict], list[dict]]:
    name = norm(model)
    key = ds["name"]
    primary = ents.primary.get(key) or f"{name}_row"
    fields = {f["name"]: f for f in ds.get("fields") or []}
    sm: dict = {"name": name}
    if ds.get("description"):
        sm["description"] = ds["description"][:DESCRIPTION_LIMIT]
    sm["model"] = f"ref('{model}')"
    entities: list[dict] = []
    pk_field = ds["primary_key"][0] if key in ents.primary else None
    if pk_field:
        f = fields.get(pk_field, {})
        e = {"name": primary, "type": "primary", "expr": (f.get("expression") or {}).get("sql") or pk_field}
        if f.get("description"):
            e["description"] = f["description"]
        entities.append(e)
    else:
        sm["primary_entity"] = primary
        pk = ds.get("primary_key") or []
        rep.keep("primary_entity", name, f"composite key {pk}" if pk else "no key")

    dims: list[dict] = []
    measures: list[dict] = []
    dim_of: dict[str, str] = {}  # field name, lower case -> dimension name
    time_dims: list[str] = []
    for col, f in fields.items():
        if col == pk_field:
            continue
        expr = (f.get("expression") or {}).get("sql") or col
        explicit = (f.get("dimension") or {}).get("is_time")
        is_time = explicit if explicit is not None else f.get("datatype") in TIME_TYPES
        if col in ents.unique[key]:
            entities.append({"name": ents.unique[key][col], "type": "unique", "expr": expr})
            if not is_time:
                continue
        implicit = ents.by_column.get(_not_reserved(norm(col)))  # a column named as another table's key
        entity = ents.foreign[key].get(col) or (implicit if implicit != primary else None)
        if entity:
            if entity not in {x["name"] for x in entities}:
                e = {"name": entity, "type": "foreign", "expr": expr}
                if f.get("description"):
                    e["description"] = f["description"]
                entities.append(e)
            if not is_time:
                continue
        kind = "time" if is_time else "categorical"
        dname = _dimension_name(col, kind, name, primary, ents, names, rep)
        dim_of[col.lower()] = dname
        d = {"name": dname, "type": kind, "expr": expr}
        if kind == "time":
            d["type_params"] = {"time_granularity": "day"}
            time_dims.append(dname)
        if f.get("description"):
            d["description"] = f["description"]
        meta = {}
        if f.get("ai_context"):
            meta["ai_context"] = f["ai_context"]
        da = (f.get("extended_metadata") or {}).get("default_aggregation")
        if da:
            meta["default_aggregation"] = da
        if meta:
            d["config"] = {"meta": meta}
        dims.append(d)
        if da in DEFAULT_AGG:
            measures.append({"name": f"{name}_{norm(col)}_{da}", "agg": DEFAULT_AGG[da],
                             "expr": _count(expr) if da == "count" else expr,
                             "description": f"default_aggregation {da} of {col}. {f.get('description') or ''}".strip(),
                             "_why": f"field {col}: default_aggregation {da}"})
        elif da and da != "none":
            rep.skip("measure", f"{name}.{col}", f"default_aggregation {da} has no MetricFlow aggregation")

    own, ratios = _metric_measures(ds, rep)
    measures.extend(own)
    for m in ext.get("measures") or []:
        if not isinstance(m, dict) or not m.get("name") or not m.get("agg"):
            rep.skip("measure", f"{name}.{m.get('name') if isinstance(m, dict) else m}", "an extras measure needs a name and an agg")
            continue
        measures.append({**m, "name": norm(m["name"]), "_why": "given in extras"})
    if row_counts:
        measures.append({"name": f"{name}_rows", "agg": "sum", "expr": "1", "description": f"Number of rows in {model}.",
                         "_why": "a row count"})

    # The time a measure is aggregated over.
    agg_time = None
    if ext.get("agg_time_dimension"):
        agg_time = _resolve(str(ext["agg_time_dimension"]), dim_of)
        if agg_time not in time_dims:
            rep.skip("agg_time_dimension", f"{name}: {ext['agg_time_dimension']}", "not a time dimension of this model")
            agg_time = None
    if agg_time is None and time_dims:
        agg_time = time_dims[0]
        if len(time_dims) > 1:
            rep.keep("agg_time_dimension", name, f"{agg_time}, the first of {time_dims}; guessed")
    if measures and agg_time is None:
        for mz in measures:
            rep.skip("measure", f"{name}.{mz['name']}", "the model has no time dimension to aggregate over")
        for r in ratios:
            rep.skip("metric", f"{name}.{r['name']}", "its measures were dropped: no time dimension")
        measures, ratios = [], []
    if agg_time:
        sm["defaults"] = {"agg_time_dimension": agg_time}

    # Non-additive measures: a dimension they must not be summed across, such as a snapshot date.
    non_additive = {norm(k): v for k, v in (ext.get("non_additive") or {}).items()}
    for mz in measures:
        nad = mz.pop("non_additive_dimension", None) or non_additive.get(mz["name"])
        if not nad:
            continue
        nad = dict(nad)
        target = _resolve(str(nad.get("name", "")), dim_of)
        if target not in time_dims:
            rep.skip("non_additive_dimension", f"{name}.{mz['name']}: {nad.get('name')}", "not a time dimension of this model")
            continue
        nad["name"] = target
        mz["non_additive_dimension"] = nad
        rep.keep("non_additive_dimension", f"{name}.{mz['name']}", f"not summed across {target}")

    sm["entities"] = entities
    sm["dimensions"] = dims
    if ds.get("ai_context"):
        sm["config"] = {"meta": {"ai_context": ds["ai_context"]}}
    return sm, measures, ratios


def emit(doc: dict, project: Path, extras: dict | None = None, *, row_counts: bool = False) -> Emitted:
    """Write an Ossie layer (as loaded from YAML) as dbt semantic models and metrics for one project.

    ``extras`` is what our builder would add; see the module's docstring. With ``row_counts``,
    every semantic model with a time dimension also gets a ``<model>_rows`` count metric.
    """
    rep = _Report()
    models = project_models(Path(project))
    keep = _datasets_on_models(doc, models, rep)
    ents = _entities(doc, keep, rep)
    names = _Names()
    semantic_models, metrics = [], []
    ext_all = (extras or {}).get("datasets") or {}
    for ds, model in keep:
        sm, measures, ratios = _semantic_model(ds, model, ents, names, ext_all.get(ds["name"]) or {}, row_counts, rep)
        rep.keep("semantic_model", sm["name"], f"dataset {ds['name']} is the dbt model {model}")
        for mz in measures:
            mz["name"] = names.global_name(mz["name"], sm["name"], "measure", rep)
        for r in ratios:
            r["name"] = names.global_name(r["name"], sm["name"], "metric", rep)
        for mz in measures:
            why = mz.pop("_why")
            rep.keep("metric", f"{sm['name']}.{mz['name']}", why)
            label = mz.pop("_label", None) or mz["name"].replace("_", " ")
            meta = mz.pop("_meta", None)
            if meta:
                mz["config"] = {"meta": meta}
            if not mz.get("description"):
                mz.pop("description", None)
            metrics.append({"name": mz["name"], "label": label, "description": mz.get("description") or why[:1].upper() + why[1:] + ".",
                            "type": "simple", "type_params": {"measure": mz["name"]}})
        for r in ratios:
            rep.keep("metric", f"{sm['name']}.{r['name']}", r["why"])
            metrics.append({"name": r["name"], "label": r["label"],
                            "description": r["description"] or r["why"][:1].upper() + r["why"][1:] + ".", "type": "ratio",
                            "type_params": {"numerator": r["num"]["name"], "denominator": r["den"]["name"]}})
        if measures:
            sm["measures"] = measures
        semantic_models.append(sm)
    for m in doc.get("metrics") or []:
        rep.skip("metric", m["name"], "a metric across datasets; we write dataset metrics only")

    out: dict = {"version": 2, "semantic_models": semantic_models}
    if metrics:
        out["metrics"] = metrics
    files = {}
    if SPINE_MODEL in models:
        rep.skip("time_spine", SPINE_MODEL, "the project already has a model of this name")
    else:  # dbt 1.10 wants a day time spine as soon as there are semantic models
        out["models"] = [{"name": SPINE_MODEL, "description": "Day time spine for MetricFlow, written by our Ossie bridge.",
                          "time_spine": {"standard_granularity_column": "date_day"},
                          "columns": [{"name": "date_day", "granularity": "day"}]}]
        files[SPINE_FILE] = SPINE_SQL
    files = {SEMANTIC_FILE: yaml.safe_dump(_escape_jinja(out), sort_keys=False, width=110, allow_unicode=True), **files}
    counts = {"semantic_models": len(semantic_models),
              "entities": sum(len(s["entities"]) for s in semantic_models),
              "dimensions": sum(len(s["dimensions"]) for s in semantic_models),
              "measures": sum(len(s.get("measures", [])) for s in semantic_models),
              "metrics": len(metrics)}
    return Emitted(files, {"counts": counts, "kept": rep.kept, "renamed": rep.renamed, "skipped": rep.skipped})
