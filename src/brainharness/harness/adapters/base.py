"""What every environment adapter must answer. See DESIGN.md section 5.

This is the part used so far: fingerprint, probe, tasks, a read-only query function and
verify. Starting a sealed sandbox for an Engineer task joins it with the first benchmark
adapter.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from ...brain.checks import QueryFn
from ...brain.store import Brain
from ..connect import ReadOnlyDuckDB
from ..eval.primitives import Task, Verdict


@dataclass
class TableProfile:
    schema: str
    name: str
    rows: int
    columns: list[tuple[str, str]]  # (name, type)

    @property
    def qualified(self) -> str:
        return f"{self.schema}.{self.name}"


@dataclass
class Profile:
    """What the probe found. The harness configures itself from this."""

    environment: str
    fingerprint: str
    engine: str
    tables: list[TableProfile] = field(default_factory=list)
    has_code: bool = False
    has_documents: bool = False
    has_events: bool = False
    blockers: list[str] = field(default_factory=list)

    def possible_discovery(self) -> list[str]:
        """Which kinds of discovery this environment allows."""
        kinds = ["structure", "meaning", "connections"] if self.tables else []
        if self.has_code:
            kinds += ["rules from code", "authority from lineage"]
        if self.has_documents:
            kinds.append("rules from documents")
        if self.has_events:
            kinds.append("process")
        return kinds


class EnvironmentAdapter(Protocol):
    name: str

    def fingerprint(self) -> str:
        """Changes whenever the environment's data changes."""
        ...

    def probe(self) -> Profile: ...

    def tasks(self) -> list[Task]: ...

    def query(self) -> QueryFn:
        """A read-only query function. This is all a builder may use to look at the data."""
        ...

    def verify(self, task: Task, brain: Brain) -> Verdict:
        """The environment's own judgement. An agent never grades itself."""
        ...


_USER_TABLES = "table_schema not in ('information_schema', 'pg_catalog')"


def fingerprint_with(run: QueryFn) -> str:
    """A hash of what a DuckDB database holds: every column, and every table's rows.

    The file's own bytes are not used. Two builds of the same data differ byte for byte.
    """
    parts = [repr([tuple(row) for row in run(
        "select table_schema, table_name, column_name, data_type from information_schema.columns "
        f"where {_USER_TABLES} order by 1, 2, ordinal_position"
    )])]
    for schema, name in run(
        f"select table_schema, table_name from information_schema.tables where {_USER_TABLES} order by 1, 2"
    ):
        parts.append(repr([tuple(row) for row in run(f"select count(*), bit_xor(hash(t)) from {schema}.{name} t")]))
    return "content:" + hashlib.sha256("\n".join(parts).encode()).hexdigest()[:16]


def probe_with(run: QueryFn, environment: str) -> Profile:
    """Profile a DuckDB database through a query function, wherever the database is."""
    profile = Profile(environment=environment, fingerprint=fingerprint_with(run), engine="duckdb")
    for schema, name in run(
        f"select table_schema, table_name from information_schema.tables where {_USER_TABLES} order by 1, 2"
    ):
        columns = run(
            "select column_name, data_type from information_schema.columns "
            f"where table_schema = '{schema}' and table_name = '{name}' order by ordinal_position"
        )
        rows = run(f"select count(*) from {schema}.{name}")[0][0]
        profile.tables.append(TableProfile(schema, name, rows, [tuple(c) for c in columns]))
    if not profile.tables:
        profile.blockers.append("no tables found")
    return profile


class DuckDBAdapter:
    """What any environment held in one DuckDB file can answer without help: its
    fingerprint, its profile, and a read-only query function. Tasks and the judge belong to
    the environment, so a subclass adds them."""

    name = "duckdb"

    def __init__(self, path: Path | str):
        self.path = Path(path)

    def query(self) -> ReadOnlyDuckDB:
        return ReadOnlyDuckDB(self.path)

    def fingerprint(self) -> str:
        with self.query() as run:
            return fingerprint_with(run)

    def probe(self) -> Profile:
        with self.query() as run:
            return probe_with(run, self.name)
