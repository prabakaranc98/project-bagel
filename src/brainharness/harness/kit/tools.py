"""The one way to act that an agent has on a database: a read-only ``sql`` tool."""

from __future__ import annotations

from langchain_core.tools import BaseTool, StructuredTool, ToolException
from pydantic import BaseModel, Field

from ...brain.checks import QueryFn

SQL_DESCRIPTION = (
    "Run one read-only SQL query against the database (DuckDB dialect) and get the result "
    "as text: a line of column names, then one line per row. At most {max_rows} rows are "
    "shown, and a longer result says that it was cut. The connection is read-only, so a "
    "statement that would change data fails. An error comes back as the database's own message."
)


class SqlArgs(BaseModel):
    query: str = Field(description="One SELECT, WITH, DESCRIBE, SHOW or SUMMARIZE statement.")


def _cell(value, max_cell: int) -> str:
    text = "null" if value is None else str(value)
    return text if len(text) <= max_cell else text[:max_cell] + "..."


def format_rows(columns: list[str], rows: list[tuple], more: bool, max_cell: int = 120) -> str:
    lines = [" | ".join(columns)] if columns else []
    lines += [" | ".join(_cell(v, max_cell) for v in row) for row in rows]
    if more:
        lines.append(f"(first {len(rows)} rows shown; there are more. Narrow the query or aggregate.)")
    else:
        lines.append(f"({len(rows)} row{'' if len(rows) == 1 else 's'})")
    return "\n".join(lines)


def make_sql_tool(run_query: QueryFn, max_rows: int = 40) -> BaseTool:
    """A ``sql`` tool over one read-only query function.

    If the query function has a ``table`` method, column names are shown and only the rows
    needed are fetched. Otherwise the rows come back without a header.
    """

    def sql(query: str) -> str:
        try:
            table = getattr(run_query, "table", None)
            if table is not None:
                columns, rows, more = table(query, max_rows)
            else:
                fetched = list(run_query(query))
                columns, rows, more = [], fetched[:max_rows], len(fetched) > max_rows
        except Exception as exc:
            raise ToolException(f"{type(exc).__name__}: {exc}") from None
        return format_rows(columns, rows, more)

    return StructuredTool.from_function(
        sql, name="sql", description=SQL_DESCRIPTION.format(max_rows=max_rows),
        args_schema=SqlArgs, handle_tool_error=True,
    )
