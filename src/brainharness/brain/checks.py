"""Running a statement's check, and what the result does to its status.

The brain holds no connection to any organization. Whoever calls these functions supplies
``run_query``, a function that takes a query and returns its rows.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone

from .schema import Statement, Status
from .store import Brain

QueryFn = Callable[[str], Sequence[tuple]]


@dataclass(frozen=True)
class CheckResult:
    id: str
    passed: bool | None  # None: the statement has no check
    rows: int = 0
    error: str | None = None


def run_check(statement: Statement, run_query: QueryFn) -> CheckResult:
    """A check passes when its query returns zero rows. A query that errors counts as failed."""
    if not (statement.check and statement.check.strip()):
        return CheckResult(statement.id, None)
    try:
        rows = run_query(statement.check)
    except Exception as exc:  # a renamed column or a missing table lands here
        return CheckResult(statement.id, False, 0, f"{type(exc).__name__}: {exc}")
    return CheckResult(statement.id, len(rows) == 0, len(rows))


def next_status(current: Status, passed: bool | None) -> Status:
    """The life of a statement. See BRAIN.md section 9.1."""
    if passed is None:
        return current
    if passed:
        return Status.tested if current in (Status.candidate, Status.stale) else current
    if current is Status.candidate:
        return Status.retired
    if current in (Status.tested, Status.endorsed):
        return Status.stale
    return current


def save_checked(brain: Brain, statement: Statement, result: CheckResult) -> Statement:
    """Save a statement with the status that follows from a check result.

    A statement that is not in the brain yet is written either way, so a failed proposal
    is kept as retired and not lost.
    """
    new_status = next_status(statement.status, result.passed)
    changes: dict = {"status": new_status}
    if new_status is Status.retired and statement.status is not Status.retired:
        changes["superseded_at"] = datetime.now(timezone.utc).replace(microsecond=0)
    saved = statement.model_copy(update=changes)
    if new_status != statement.status or statement.id not in brain:
        brain.put(saved)
    return saved


def apply_check(brain: Brain, statement_id: str, run_query: QueryFn) -> CheckResult:
    """Run one statement's check and save the status that follows from it."""
    statement = brain.get(statement_id)
    result = run_check(statement, run_query)
    save_checked(brain, statement, result)
    return result


def check_all(
    brain: Brain, run_query: QueryFn, statuses: Iterable[Status] | None = None
) -> list[CheckResult]:
    """Run the checks of every statement, or of those in the given statuses."""
    wanted = set(statuses) if statuses is not None else None
    results = []
    for statement in brain.all():
        if wanted is not None and statement.status not in wanted:
            continue
        results.append(apply_check(brain, statement.id, run_query))
    return results
