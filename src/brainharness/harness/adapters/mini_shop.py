"""Adapter for the workbench's synthetic mini-shop."""

from __future__ import annotations

import hashlib
from pathlib import Path

from ...brain.store import Brain
from ...workbench import mini_shop
from ..connect import ReadOnlyDuckDB
from ..eval.primitives import Task, Verdict
from ..eval.scoring import recovery
from .base import Profile, TableProfile

RECOVER = Task(
    id="mini-shop.recover",
    environment=mini_shop.ENVIRONMENT,
    operation="discover",
    statement="Find the keys, joins and rules of this database and state each with a check.",
    tags={"gold": "known by construction"},
)


class MiniShopAdapter:
    name = mini_shop.ENVIRONMENT

    def __init__(self, path: Path | str, seed: int = 0, build: bool = True):
        self.path = Path(path)
        self.seed = seed
        if build or not self.path.exists():
            mini_shop.build(self.path, seed=seed)

    def fingerprint(self) -> str:
        """A hash of what the database holds: every column, and every table's rows.

        The file's own bytes are not used. Two builds from the same seed hold the same data
        and still differ byte for byte.
        """
        with self.query() as run:
            parts = [repr(run(
                "select table_schema, table_name, column_name, data_type "
                "from information_schema.columns "
                "where table_schema not in ('information_schema', 'pg_catalog') "
                "order by 1, 2, ordinal_position"
            ))]
            tables = run(
                "select table_schema, table_name from information_schema.tables "
                "where table_schema not in ('information_schema', 'pg_catalog') order by 1, 2"
            )
            for schema, name in tables:
                parts.append(repr(run(f"select count(*), bit_xor(hash(t)) from {schema}.{name} t")))
        return "content:" + hashlib.sha256("\n".join(parts).encode()).hexdigest()[:16]

    def query(self) -> ReadOnlyDuckDB:
        return ReadOnlyDuckDB(self.path)

    def probe(self) -> Profile:
        profile = Profile(environment=self.name, fingerprint=self.fingerprint(), engine="duckdb")
        with self.query() as run:
            tables = run(
                "select table_schema, table_name from information_schema.tables "
                "where table_schema not in ('information_schema', 'pg_catalog') "
                "order by 1, 2"
            )
            for schema, name in tables:
                columns = run(
                    "select column_name, data_type from information_schema.columns "
                    f"where table_schema = '{schema}' and table_name = '{name}' "
                    "order by ordinal_position"
                )
                rows = run(f"select count(*) from {schema}.{name}")[0][0]
                profile.tables.append(TableProfile(schema, name, rows, [tuple(c) for c in columns]))
        if not profile.tables:
            profile.blockers.append("no tables found")
        return profile

    def tasks(self) -> list[Task]:
        return [RECOVER]

    def verify(self, task: Task, brain: Brain) -> Verdict:
        if task.id != RECOVER.id:
            raise ValueError(f"unknown task {task.id!r}")
        # Only truths that carry a check can ever be delivered, so only they are targets.
        targets = [t for t in mini_shop.truths() if t.check]
        result = recovery(brain.deliverable(), targets)
        return Verdict(score=result["recall"], details=result)
