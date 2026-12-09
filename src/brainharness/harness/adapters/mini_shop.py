"""Adapter for the workbench's synthetic mini-shop."""

from __future__ import annotations

from pathlib import Path

from ...brain.store import Brain
from ...workbench import mini_shop
from ..eval.primitives import Task, Verdict
from ..eval.scoring import recovery
from .base import DuckDBAdapter

RECOVER = Task(
    id="mini-shop.recover",
    environment=mini_shop.ENVIRONMENT,
    operation="discover",
    statement="Find the keys, joins and rules of this database and state each with a check.",
    tags={"gold": "known by construction"},
)


class MiniShopAdapter(DuckDBAdapter):
    name = mini_shop.ENVIRONMENT

    def __init__(self, path: Path | str, seed: int = 0, build: bool = True):
        super().__init__(path)
        self.seed = seed
        if build or not self.path.exists():
            mini_shop.build(self.path, seed=seed)

    def tasks(self) -> list[Task]:
        return [RECOVER]

    def verify(self, task: Task, brain: Brain) -> Verdict:
        if task.id != RECOVER.id:
            raise ValueError(f"unknown task {task.id!r}")
        # Only truths that carry a check can ever be delivered, so only they are targets.
        targets = [t for t in mini_shop.truths() if t.check]
        result = recovery(brain.deliverable(), targets)
        return Verdict(score=result["recall"], details=result)
