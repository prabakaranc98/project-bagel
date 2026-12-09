"""Read-only access to a DuckDB file.

The connection is opened read-only, so a query cannot change the data whatever it says.
An instance is callable and can be handed to the brain as its query function.

A model may ask for several tool calls in one turn, and the agent graph runs them in
threads. One connection serves one query at a time, so each query waits for its turn here.
"""

from __future__ import annotations

import threading
from pathlib import Path

import duckdb


class ReadOnlyDuckDB:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self._con = duckdb.connect(str(self.path), read_only=True)
        self._turn = threading.Lock()

    def __call__(self, sql: str) -> list[tuple]:
        with self._turn:
            return self._con.execute(sql).fetchall()

    def table(self, sql: str, max_rows: int) -> tuple[list[str], list[tuple], bool]:
        """Column names, at most ``max_rows`` rows, and whether more rows exist.

        Only ``max_rows + 1`` rows are fetched, so a query over a large table stays cheap.
        """
        with self._turn:
            cursor = self._con.execute(sql)
            columns = [d[0] for d in cursor.description or []]
            rows = cursor.fetchmany(max_rows + 1)
        return columns, rows[:max_rows], len(rows) > max_rows

    def close(self) -> None:
        self._con.close()

    def __enter__(self) -> "ReadOnlyDuckDB":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
