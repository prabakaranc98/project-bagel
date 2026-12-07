"""Environment connectors: how the harness reaches one kind of thing in an environment."""

from .duckdb_conn import ReadOnlyDuckDB

__all__ = ["ReadOnlyDuckDB"]
