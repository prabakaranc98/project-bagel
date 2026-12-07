"""What every environment adapter must answer. See DESIGN.md section 5.

This is the part used so far: fingerprint, probe, tasks, a read-only query function and
verify. Starting a sealed sandbox for an Engineer task joins it with the first benchmark
adapter.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from ...brain.checks import QueryFn
from ...brain.store import Brain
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
