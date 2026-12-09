"""A baseline Discover with no model in it.

It proposes two kinds of statement from plain profiling:

- a key, for a column whose values are all present and all different;
- a relationship, where a column in another table has the same name as a key and every
  value in it appears in that key.

Each proposal is saved as a candidate and then goes through its check like any other. The
baseline cannot find keys of several columns, what a code means, or any rule.
"""

from __future__ import annotations

import time

from ...brain.checks import CheckResult, QueryFn, apply_check
from ...brain.schema import Evidence, Statement, StatementType
from ...brain.store import Brain
from ..adapters.base import Profile
from ..trace import TraceRecorder

FOUND_BY = "mechanical-baseline"


def _sql(run_query: QueryFn, trace: TraceRecorder | None, sql: str) -> list[tuple]:
    started = time.perf_counter()
    try:
        rows = run_query(sql)
    except Exception as exc:
        if trace:
            trace.step("tool", "sql", args={"sql": sql}, ok=False,
                       error=f"{type(exc).__name__}: {exc}",
                       ms=round((time.perf_counter() - started) * 1000, 2))
        raise
    if trace:
        trace.step("tool", "sql", args={"sql": sql}, ok=True, rows=len(rows),
                   ms=round((time.perf_counter() - started) * 1000, 2))
    return rows


def _propose(brain: Brain, trace: TraceRecorder | None, statement: Statement) -> None:
    brain.put(statement)
    if trace:
        trace.step("brain", statement.id, action="propose", type=statement.type.value)


def discover_mechanical(
    profile: Profile, run_query: QueryFn, brain: Brain, trace: TraceRecorder | None = None
) -> list[CheckResult]:
    if trace:
        trace.step("node", "discover_mechanical", event="start", tables=len(profile.tables))

    keys: list[tuple[str, str]] = []  # (qualified table, column)
    for table in profile.tables:
        if table.rows == 0:
            continue
        for column, _type in table.columns:
            rows, distinct, present = _sql(
                run_query, trace,
                f"select count(*), count(distinct {column}), count({column}) from {table.qualified}",
            )[0]
            if rows == distinct == present:
                keys.append((table.qualified, column))
                _propose(brain, trace, Statement(
                    id=f"key.{table.qualified}.{column}".lower(),
                    type=StatementType.key, level=1,
                    statement=f"{column} identifies one row of {table.qualified}.",
                    anchors=[f"{table.qualified}.{column}"],
                    evidence=[Evidence(kind="profile", ref=f"profile:{table.qualified}.{column}")],
                    check=f"select {column} from {table.qualified} group by {column} having count(*) > 1",
                    found_by=FOUND_BY,
                ))

    for parent, column in keys:
        for table in profile.tables:
            if table.qualified == parent or column not in [c for c, _ in table.columns]:
                continue
            check = (
                f"select c.{column} from {table.qualified} c left join {parent} p "
                f"on c.{column} = p.{column} where p.{column} is null"
            )
            if _sql(run_query, trace, check):
                continue  # some values have no match: not a relationship
            _propose(brain, trace, Statement(
                id=f"rel.{table.qualified}.{parent}.{column}".lower(),
                type=StatementType.relationship, level=2,
                statement=f"Every row of {table.qualified} refers to one row of {parent} through {column}.",
                anchors=[f"{table.qualified}.{column}", f"{parent}.{column}"],
                evidence=[Evidence(kind="profile", ref=f"overlap:{table.qualified}.{column}->{parent}.{column}")],
                check=check,
                found_by=FOUND_BY,
            ))

    results = []
    for statement in brain.all():
        result = apply_check(brain, statement.id, lambda sql: _sql(run_query, trace, sql))
        results.append(result)
        if trace:
            trace.step("brain", statement.id, action="check", passed=result.passed, rows=result.rows)
    if trace:
        trace.step("node", "discover_mechanical", event="end", proposed=len(results),
                   admitted=sum(1 for r in results if r.passed))
    return results
