"""Scoring. Pure functions over records and statements; no model involved."""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Iterable

from ...brain.schema import Statement
from .primitives import Record


def pass_rate(records: Iterable[Record]) -> float | None:
    """Share of attempts that passed. Attempts with no pass mark are left out."""
    marks = [r.verdict.passed for r in records if r.verdict.passed is not None]
    return sum(marks) / len(marks) if marks else None


def pass_all_k(records: Iterable[Record]) -> float | None:
    """Share of tasks that passed on every attempt, within each setting."""
    groups: dict[tuple[str, str], list[bool]] = defaultdict(list)
    for r in records:
        if r.verdict.passed is not None:
            groups[(r.setting.name, r.task.id)].append(r.verdict.passed)
    return sum(all(v) for v in groups.values()) / len(groups) if groups else None


def paired_bootstrap(
    a: dict[str, float], b: dict[str, float], n: int = 2000, seed: int = 0
) -> tuple[float, float, float]:
    """Mean of (b - a) over the tasks both have, with a 95% interval from resampling tasks.

    The settings run on the same tasks, so the comparison is paired.
    """
    tasks = sorted(set(a) & set(b))
    if not tasks:
        raise ValueError("the two settings share no tasks")
    diffs = [b[t] - a[t] for t in tasks]
    mean = sum(diffs) / len(diffs)
    rng = random.Random(seed)
    means = sorted(
        sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(n)
    )
    return mean, means[int(0.025 * n)], means[int(0.975 * n) - 1]


def _key(statement: Statement) -> tuple[str, tuple[str, ...]]:
    return statement.type.value, tuple(sorted(statement.anchors))


def recovery(found: Iterable[Statement], truths: Iterable[Statement]) -> dict:
    """How many known truths a brain holds. Two statements match on type and anchors.

    ``extra`` lists statements the brain holds that are not among the known truths. An
    extra may still be true; it is only not one of the truths we wrote down.
    """
    found, truths = list(found), list(truths)
    want = {_key(t): t.id for t in truths}
    have = {_key(f): f.id for f in found}
    matched = sorted(want[k] for k in want if k in have)
    missed = sorted(want[k] for k in want if k not in have)
    extra = sorted(have[k] for k in have if k not in want)
    return {
        "recall": len(matched) / len(want) if want else None,
        "precision": len(matched) / len(have) if have else None,
        "matched": matched,
        "missed": missed,
        "extra": extra,
    }
