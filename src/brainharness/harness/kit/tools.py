"""The one way to act that an agent has: a read-only ``sql`` tool on a database, or ``bash`` in a sandbox."""

from __future__ import annotations

from collections.abc import Callable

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


# A shell in a sandbox: a command and a time limit in seconds go in; what it printed and its exit code come out.
ShellFn = Callable[[str, int], tuple[str, int]]

BASH_DESCRIPTION = (
    "Run one shell command in the sandbox (bash, starting in {cwd}) and get what it printed, "
    "output and errors together, then its exit code. Each call is a fresh shell: a `cd` or a "
    "variable does not carry over, but files do. A long output is cut in the middle and says "
    "so. A command still running after {timeout} seconds is stopped."
)


class BashArgs(BaseModel):
    command: str = Field(description="One shell command. A here-document is fine for writing a file.")


def clip_middle(text: str, max_chars: int) -> str:
    """Keep the start and the end of a long output: the end is where an error usually is."""
    if len(text) <= max_chars:
        return text
    head, tail = max_chars * 2 // 3, max_chars // 3
    return f"{text[:head]}\n... [{len(text) - head - tail} characters cut] ...\n{text[-tail:]}"


def make_bash_tool(shell: ShellFn, cwd: str = "/app", max_chars: int = 6000, timeout: int = 120) -> BaseTool:
    """A ``bash`` tool over one sandbox. A failing command is a result, not a tool error:
    the exit code is the last line, and the model reads it like any other output."""

    def bash(command: str) -> str:
        try:
            output, code = shell(command, timeout)
        except Exception as exc:  # the sandbox itself failed, which the model cannot fix by retrying blindly
            raise ToolException(f"the sandbox did not run the command: {type(exc).__name__}: {exc}") from None
        return f"{clip_middle(output.rstrip(), max_chars)}\n[exit code {code}]".lstrip()

    return StructuredTool.from_function(
        bash, name="bash", description=BASH_DESCRIPTION.format(cwd=cwd, timeout=timeout),
        args_schema=BashArgs, handle_tool_error=True,
    )
