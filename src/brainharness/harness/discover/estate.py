"""Discovery on a large estate, the stages that need no model.

DESIGN.md section 21. Code decides what code can decide, so that agents are left only the
work that needs judgement:

    inventory   schemas, tables, views, columns, types, rows
    lineage     from each view's SQL: the tables it reads and the joins it writes
    keys        candidate keys: columns that are unique and never missing, ranked
    joins       candidate joins: a column that names a key owned by exactly one table,
                tested for inclusion; the joins seen in view code are evidence too
    draft       an Apache Ossie model from the above, to be checked and then judged

Declared constraints are never read by these stages. They are what judges the keys, so a
builder that read them would grade itself (``declared_keys`` is for evaluation only).
Everything reaches the data through a read-only query function.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from ...brain.checks import QueryFn

SYSTEM_SCHEMAS = ("information_schema", "pg_catalog")
ID_NAME = re.compile(r"(^id$|_id$|_key$|_code$|^code$|_number$|_no$)", re.I)
CAMEL_ID = re.compile(r"[a-z0-9](Id|ID|Key)$")  # raceId, driverID: f1's raw tables name keys this way
DBT_PREFIX = re.compile(r"^(stg|int|dim|fct|fact|raw|base|src|tmp)_")


def is_identifier(column: str) -> bool:
    return bool(ID_NAME.search(column) or CAMEL_ID.search(column))


def key_stem(column: str) -> str:
    """The thing a key names: order for order_id, race for raceId."""
    stem = re.sub(r"(Id|ID|Key)$", "", column) if CAMEL_ID.search(column) else column
    return re.sub(r"_(id|key|code|number|no)$", "", stem.lower())


def base_name(table: str) -> str:
    """A dbt model's name without its layer prefix or source: stg_f1_dataset__drivers is drivers."""
    name = table.lower().rsplit("__", 1)[-1]
    while DBT_PREFIX.match(name):
        name = DBT_PREFIX.sub("", name, count=1)
    return name


@dataclass
class Table:
    schema: str
    name: str
    kind: str  # table or view
    rows: int | None
    columns: list[tuple[str, str]]  # (name, type)
    sql: str | None = None  # a view's definition

    @property
    def qualified(self) -> str:
        return f"{self.schema}.{self.name}"


@dataclass
class Inventory:
    tables: dict[str, Table] = field(default_factory=dict)  # by qualified name, lower case

    def of_kind(self, kind: str) -> list[Table]:
        return [t for t in self.tables.values() if t.kind == kind]

    def find(self, name: str) -> Table | None:
        """A table by qualified or bare name. A bare name must be unique across schemas.
        A three-part name (catalog.schema.table) is read without its catalog."""
        name = name.lower().replace('"', "")
        if name.count(".") == 2:
            name = name.split(".", 1)[1]
        if name in self.tables:
            return self.tables[name]
        hits = [t for k, t in self.tables.items() if k.split(".", 1)[1] == name]
        return hits[0] if len(hits) == 1 else None


def _q(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


def inventory(run_query: QueryFn, schemas: tuple[str, ...] | None = None, count_rows: bool = True) -> Inventory:
    """Every table and view, with columns and row counts. Views carry their SQL."""
    where = "table_schema not in ('information_schema', 'pg_catalog')"
    inv = Inventory()
    kinds = {(s, n): ("view" if k == "VIEW" else "table") for s, n, k in run_query(
        f"select table_schema, table_name, table_type from information_schema.tables where {where}")}
    columns: dict[tuple[str, str], list] = defaultdict(list)
    for s, n, c, d in run_query(
            f"select table_schema, table_name, column_name, data_type from information_schema.columns "
            f"where {where} order by table_schema, table_name, ordinal_position"):
        columns[(s, n)].append((c, d))
    views = {(s, n): sql for s, n, sql in run_query(
        "select schema_name, view_name, sql from duckdb_views() where not internal")}
    for (s, n), kind in kinds.items():
        if schemas and s not in schemas:
            continue
        rows = None
        if count_rows and kind == "table":
            rows = run_query(f"select count(*) from {_q(s)}.{_q(n)}")[0][0]
        inv.tables[f"{s}.{n}".lower()] = Table(s, n, kind, rows, columns[(s, n)], views.get((s, n)))
    return inv


# ----------------------------------------------------------------------------------------
# Lineage, from view SQL
# ----------------------------------------------------------------------------------------
# DuckDB stores a join as FROM (a AS x INNER JOIN b AS y ON ...), with a bracket after FROM.
_RELATION = re.compile(r"\b(?:from|join)\s+\(*\s*((?:\"?[\w$]+\"?\.){0,2}\"?[\w$]+\"?)(?:\s+(?:as\s+)?(?!on\b|using\b|where\b|join\b|left\b|right\b|inner\b|full\b|cross\b|group\b|order\b|limit\b|union\b)(\w+))?", re.I)
_EQUALITY = re.compile(r"\b(\w+)\.\"?(\w+)\"?\s*=\s*(\w+)\.\"?(\w+)\"?")


@dataclass(frozen=True)
class JoinSeen:
    left: str  # schema.table.column, lower case
    right: str
    view: str  # where it was written


def origins(inv: Inventory, reads: dict[str, set[str]]) -> dict[str, str]:
    """For each view that reads exactly one relation, the table at the end of that chain.

    A staging view usually renames nothing that matters for a join, so a join written
    between two such views is evidence of a join between the tables under them.
    """
    out = {}
    for view in reads:
        seen, here = set(), view
        while here in reads and len(reads[here]) == 1 and here not in seen:
            seen.add(here)
            here = next(iter(reads[here]))
        if here != view and inv.tables.get(here) is not None and inv.tables[here].kind == "table":
            out[view] = here
    return out


def joins_on_tables(inv: Inventory, seen: list[JoinSeen], origin: dict[str, str]) -> set[tuple[str, str]]:
    """Joins seen in code, traced back to the tables under single-source views, where the
    column exists there under the same name."""
    out = set()
    for j in seen:
        ends = []
        for side in (j.left, j.right):
            rel, col = side.rsplit(".", 1)
            base = origin.get(rel, rel)
            table = inv.tables.get(base)
            if table is None or table.kind != "table" or col not in {c.lower() for c, _ in table.columns}:
                break
            ends.append(f"{base}.{col}")
        if len(ends) == 2 and ends[0].rsplit(".", 1)[0] != ends[1].rsplit(".", 1)[0]:
            out.add(tuple(sorted(ends)))
    return out


_CTE_START = re.compile(r"(?:\bwith\s+|,\s*)(\w+)\s+as\s+\(", re.I)


def _ctes(sql: str) -> dict[str, str]:
    """Each CTE's name and body, found by matching brackets."""
    out = {}
    for m in _CTE_START.finditer(sql):
        depth, i = 1, m.end()
        while i < len(sql) and depth:
            depth += {"(": 1, ")": -1}.get(sql[i], 0)
            i += 1
        out[m.group(1).lower()] = sql[m.end():i - 1]
    return out


def lineage(inv: Inventory) -> tuple[dict[str, set[str]], list[JoinSeen]]:
    """For each view, the relations it reads; and every equality join written in a view.

    This reads SQL text with patterns, not a parser. A CTE that reads one relation stands
    for that relation, as dbt models write `with orders as (select * from ...)`. A name it
    cannot place is left out.
    """
    reads: dict[str, set[str]] = {}
    seen: list[JoinSeen] = []
    for view in inv.of_kind("view"):
        sql = re.sub(r"--[^\n]*", " ", view.sql or "")
        alias: dict[str, Table] = {}
        found = set()
        for cte, body in _ctes(sql).items():  # a CTE over one relation stands for it
            inner = {t.qualified.lower(): t for n, _ in _RELATION.findall(body)
                     if (t := alias.get(n.lower()) or inv.find(n.replace('"', ""))) is not None}
            if len(inner) == 1:
                alias[cte] = next(iter(inner.values()))
        for name, al in _RELATION.findall(sql):
            target = alias.get(name.lower()) or inv.find(name.replace('"', ""))
            if target is None or target is view:
                continue
            found.add(target.qualified.lower())
            alias[(al or target.name).lower()] = target
            alias.setdefault(target.name.lower(), target)
        reads[view.qualified.lower()] = found
        for a1, c1, a2, c2 in _EQUALITY.findall(sql):
            t1, t2 = alias.get(a1.lower()), alias.get(a2.lower())
            if t1 is None or t2 is None or t1 is t2:
                continue
            cols1 = {c.lower() for c, _ in t1.columns}
            cols2 = {c.lower() for c, _ in t2.columns}
            if c1.lower() in cols1 and c2.lower() in cols2:
                left, right = sorted([f"{t1.qualified}.{c1}".lower(), f"{t2.qualified}.{c2}".lower()])
                seen.append(JoinSeen(left, right, view.qualified.lower()))
    return reads, seen


# ----------------------------------------------------------------------------------------
# Candidate keys
# ----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class KeyCandidate:
    table: str  # schema.table, lower case
    column: str
    rank: int  # 0 is best
    reason: str


def bookkeeping_columns(inv: Inventory, tables: list[Table], share: float = 0.10) -> set[str]:
    """Column names that are load metadata, not business data: a leading underscore, or a
    name found in more than ``share`` of the tables that is not named as an identifier.
    An identifier found everywhere is a common join column, and is kept: a first run set
    aside customer_id this way, and lost the key of the customers table."""
    counts = Counter(c.lower() for t in tables for c, _ in t.columns)
    # Identifiers are judged on the name as written: lower case would hide raceId's capital.
    named_id = {c.lower() for t in tables for c, _ in t.columns if is_identifier(c)}
    return {c for c, n in counts.items() if c.startswith("_") or (n > share * len(tables) and c not in named_id)}


def candidate_keys(run_query: QueryFn, inv: Inventory, tables: list[Table] | None = None) -> dict[str, list[KeyCandidate]]:
    """For each table, the columns that are unique and never missing, best first.

    A column passes only if every row has a value and no value repeats. Then the names
    decide the order: the table's own name with an identifier suffix, then any identifier
    name, then the rest. Bookkeeping columns are left out.
    """
    tables = tables if tables is not None else inv.of_kind("table")
    skip = bookkeeping_columns(inv, tables)
    out: dict[str, list[KeyCandidate]] = {}
    for t in tables:
        if not t.rows:
            continue
        cols = [c for c, _ in t.columns if c.lower() not in skip]
        if not cols:
            continue
        parts = ", ".join(f"count(distinct {_q(c)}), count({_q(c)})" for c in cols)
        try:
            counts = run_query(f"select {parts} from {_q(t.schema)}.{_q(t.name)}")[0]
        except Exception:  # a relation that cannot be scanned has no key to offer
            continue
        unique = [c for i, c in enumerate(cols) if counts[2 * i] == t.rows and counts[2 * i + 1] == t.rows]
        stem = base_name(t.name).rstrip("s")
        ranked = []
        for c in unique:
            low = c.lower()
            if is_identifier(c) and (low.startswith(stem) or stem.endswith(key_stem(c)) or key_stem(c).startswith(stem)):
                ranked.append(KeyCandidate(t.qualified.lower(), c, 0, "the table's own name, as an identifier"))
            elif is_identifier(c):
                ranked.append(KeyCandidate(t.qualified.lower(), c, 1, "an identifier name"))
            else:
                ranked.append(KeyCandidate(t.qualified.lower(), c, 2, "unique, but not named as an identifier"))
        out[t.qualified.lower()] = sorted(ranked, key=lambda k: (k.rank, cols.index(k.column)))
    return out


def chosen_keys(candidates: dict[str, list[KeyCandidate]]) -> dict[str, KeyCandidate]:
    """One key for each table, where one stands out: the best candidate named as an identifier."""
    return {t: c[0] for t, c in candidates.items() if c and c[0].rank <= 1}


# ----------------------------------------------------------------------------------------
# Candidate joins
# ----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class JoinCandidate:
    child: str  # schema.table.column, lower case
    parent: str  # schema.table.column of a chosen key
    matched: int  # child rows whose value is found in the parent
    present: int  # child rows with a value
    seen_in_code: bool

    @property
    def holds(self) -> bool:
        return self.present > 0 and self.matched == self.present

    @property
    def orphans(self) -> int:
        return self.present - self.matched

    def mostly(self, share: float = 0.95) -> bool:
        """A join that holds for most rows: a real join over data with orphans, which a
        check will report. Found on data-eng-bench: 2,017 of 2,037 orders have a customer."""
        return self.present > 0 and self.matched >= share * self.present


def candidate_joins(run_query: QueryFn, inv: Inventory, keys: dict[str, KeyCandidate],
                    seen: list[JoinSeen] = (), tables: list[Table] | None = None) -> tuple[list[JoinCandidate], list[str]]:
    """Joins from a column to a chosen key whose column name is owned by exactly one table.

    Returns the tested candidates, and the key names that more than one table owns: those
    are left for judgement, not guessed.
    """
    tables = tables if tables is not None else inv.of_kind("table")
    owners: dict[str, list[str]] = defaultdict(list)
    for table, key in keys.items():
        owners[key.column.lower()].append(table)
    # When several tables own a key name, the one named after it owns it: order_id belongs
    # to orders. Found on data-eng-bench, where 69 key names had more than one owner.
    for name, tabs in list(owners.items()):
        if len(tabs) > 1:
            stem = key_stem(name)
            forms = (stem, stem + "s", stem + "es", stem[:-1] + "ies")
            named = [t for t in tabs if t.rsplit(".", 1)[1] in forms]
            if len(named) != 1:  # dbt repeats a table through its layers: the staging copy owns the key
                named = [t for t in tabs if base_name(t.rsplit(".", 1)[1]) in forms]
                if len(named) > 1:
                    named = [t for t in named if t.rsplit(".", 1)[1].startswith("stg_")] or named
            if len(named) == 1:
                owners[name] = named
    ambiguous = sorted(n for n, o in owners.items() if len(o) > 1)
    in_code = {(j.left, j.right) for j in seen} if seen and isinstance(next(iter(seen)), JoinSeen) else set(seen)
    out = []
    for t in tables:
        for c, _ in t.columns:
            parents = owners.get(c.lower(), [])
            if len(parents) != 1 or parents[0] == t.qualified.lower():
                continue
            parent = inv.tables[parents[0]]
            key = keys[parents[0]].column
            try:
                matched, present = run_query(
                    f"select count(*) filter (where p.{_q(key)} is not null), count(*) "
                    f"from {_q(t.schema)}.{_q(t.name)} c left join {_q(parent.schema)}.{_q(parent.name)} p "
                    f"on c.{_q(c)} = p.{_q(key)} where c.{_q(c)} is not null")[0]
            except Exception:  # columns that cannot be compared, such as text against integers, do not join
                # Found on ADE-bench: a text product_id beside an integer one stopped a trial's setup.
                continue
            child, target = f"{t.qualified}.{c}".lower(), f"{parent.qualified}.{key}".lower()
            out.append(JoinCandidate(child, target, matched, present, tuple(sorted((child, target))) in in_code))
    return out, ambiguous


# ----------------------------------------------------------------------------------------
# Judging, and the draft
# ----------------------------------------------------------------------------------------
def declared_keys(run_query: QueryFn, schemas: tuple[str, ...] | None = None) -> dict[str, tuple[str, ...]]:
    """Declared primary keys. For evaluation only: no building stage may call this."""
    out = {}
    for s, n, cols in run_query("select schema_name, table_name, constraint_column_names from duckdb_constraints() "
                                "where constraint_type = 'PRIMARY KEY'"):
        if schemas and s not in schemas:
            continue
        out[f"{s}.{n}".lower()] = tuple(c.lower() for c in cols)
    return out


def judge_keys(chosen: dict[str, KeyCandidate], declared: dict[str, tuple[str, ...]]) -> dict:
    """Chosen keys against declared ones, on the tables that declare one."""
    judged = [t for t in declared if len(declared[t]) == 1]
    right = [t for t in judged if t in chosen and chosen[t].column.lower() == declared[t][0]]
    wrong = [t for t in judged if t in chosen and chosen[t].column.lower() != declared[t][0]]
    missed = [t for t in judged if t not in chosen]
    composite = [t for t in declared if len(declared[t]) > 1]
    return {"tables_with_a_declared_key": len(judged), "right": len(right), "wrong": len(wrong), "missed": len(missed),
            "composite_declared_not_judged": len(composite),
            "keys_chosen_on_tables_with_no_declared_key": len([t for t in chosen if t not in declared]),
            "examples_wrong": [(t, chosen[t].column, declared[t][0]) for t in wrong[:5]]}


def dataset_name(inv: Inventory, t: Table) -> str:
    """The table's own name, so that a dataset can be queried by its name; schema_table when two schemas share it.
    Found on ADE-bench: an agent queried a dataset named main_stg_x as a table and got an error."""
    same = [u for u in inv.tables.values() if u.name.lower() == t.name.lower()]
    return t.name.lower() if len(same) == 1 else f"{t.schema}_{t.name}".lower()


def draft_model(name: str, inv: Inventory, keys: dict[str, KeyCandidate], joins: list[JoinCandidate]) -> dict:
    """An Apache Ossie document (as a dict) from what the stages found. Every part still has
    to pass the checks before it is kept."""
    joins = [j for j in joins if j.mostly()]
    used = {t for t in keys} | {j.child.rsplit(".", 1)[0] for j in joins}
    names = {}
    datasets = []
    for qualified in sorted(used):
        t = inv.tables[qualified]
        dname = dataset_name(inv, t)
        names[qualified] = dname
        ds = {"name": dname, "source": f"{t.schema}.{t.name}",
              "fields": [{"name": c, "expression": {"sql": _q(c)}} for c, _ in t.columns]}
        if qualified in keys:
            ds["primary_key"] = [keys[qualified].column]
        datasets.append(ds)
    rels = []
    for j in joins:
        ct, cc = j.child.rsplit(".", 1)
        pt, pc = j.parent.rsplit(".", 1)
        child_col = next(c for c, _ in inv.tables[ct].columns if c.lower() == cc)
        parent_col = next(c for c, _ in inv.tables[pt].columns if c.lower() == pc)
        if ct not in names or pt not in names:
            continue
        rel = {"name": f"{names[ct]}__{child_col}".lower(), "from": names[ct], "to": names[pt],
               "from_columns": [child_col], "to_columns": [parent_col], "cardinality": "ManyToOne"}
        if j.orphans:
            rel["ai_context"] = {"instructions": f"{j.orphans} of {j.present} rows have no match: use a left join."}
        rels.append(rel)
    return {"version": "0.3.0.dev0", "name": name, "description": "A draft from profiling and lineage, before any agent.",
            "datasets": datasets, **({"relationships": rels} if rels else {})}


# ----------------------------------------------------------------------------------------
# A whole small database, at a sandbox's setup
# ----------------------------------------------------------------------------------------
def ossie_datatype(duckdb_type: str) -> str:
    """The Ossie datatype for a DuckDB column type. Anything nested or unknown is Opaque."""
    t = duckdb_type.upper().strip()
    if "[]" in t or t.startswith(("STRUCT", "MAP", "LIST", "UNION", "JSON", "BLOB")):
        return "Opaque"
    if t in ("TIMESTAMPTZ", "TIMESTAMP WITH TIME ZONE"):
        return "DateTimeTz"
    if t.startswith("TIMESTAMP") or t == "DATETIME":
        return "DateTime"
    if t == "DATE":
        return "Date"
    if t.startswith("TIME"):
        return "Time"
    if t.startswith(("DECIMAL", "NUMERIC")):
        return "Decimal"
    if t in ("DOUBLE", "FLOAT", "REAL"):
        return "Float"
    if "INT" in t:
        return "Integer"
    if t == "BOOLEAN":
        return "Boolean"
    if t.startswith("VARCHAR") or t in ("TEXT", "STRING", "UUID"):
        return "String"
    return "Opaque"


def discover_layer(run_query: QueryFn, name: str) -> dict:
    """The mechanical Discover for a database small enough to profile whole, as an Ossie document.

    Every table and view, with its row count; a key where one stands out; the joins that hold
    for most rows, with the rows that have no match; and, for a view, the relations it reads.
    No model is called. It is run at a Harbor trial's setup, where it sees only the
    environment: never a task's statement, solution or tests.
    """
    inv = inventory(run_query)
    for t in inv.of_kind("view"):
        try:
            t.rows = run_query(f"select count(*) from {_q(t.schema)}.{_q(t.name)}")[0][0]
        except Exception:  # a view that does not run is listed without a count
            t.rows = None
    profiled = [t for t in inv.tables.values() if t.rows]
    reads, seen = lineage(inv)
    keys = chosen_keys(candidate_keys(run_query, inv, profiled))
    joins, _ = candidate_joins(run_query, inv, keys, seen, profiled)
    doc = draft_model(name, inv, keys, joins)
    datasets = []
    for qualified, t in sorted(inv.tables.items()):
        size = f"{t.rows:,} rows" if t.rows is not None else "rows not counted"
        about = f"A {t.kind}, {size}."
        if reads.get(qualified):
            about += " Built from " + ", ".join(sorted(reads[qualified])) + "."
        if qualified in keys:
            about += f" {keys[qualified].column} is unique and never null, so it is taken as the key."
        ds = {"name": dataset_name(inv, t), "source": f"{t.schema}.{t.name}", "description": about,
              "fields": [{"name": c, "expression": {"sql": _q(c)}, "datatype": ossie_datatype(d)} for c, d in t.columns]}
        if qualified in keys:
            ds["primary_key"] = [keys[qualified].column]
        datasets.append(ds)
    doc["datasets"] = datasets
    doc["description"] = (f"Discovered from the database alone, with no model: {len(datasets)} tables and views, "
                          f"{len(keys)} keys and {len(doc.get('relationships', []))} joins found by profiling.")
    return doc
