"""Statement types. See BRAIN.md sections 2, 3 and 9."""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

SCHEMA_VERSION = "0.1"


class StatementType(str, Enum):
    entity = "entity"
    key = "key"
    relationship = "relationship"
    identity_link = "identity_link"
    attribute = "attribute"
    metric = "metric"
    rule = "rule"
    authority = "authority"
    process_step = "process_step"


class Status(str, Enum):
    candidate = "candidate"  # proposed, not yet checked
    tested = "tested"  # its check passes
    endorsed = "endorsed"  # a person approved it
    stale = "stale"  # its check now fails, or what it points at changed
    retired = "retired"  # could not be repaired, or was replaced; kept, never deleted


DELIVERABLE = frozenset({Status.tested, Status.endorsed})


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["profile", "code", "lineage", "document", "trace", "human"]
    ref: str


class Statement(BaseModel):
    """One thing the brain asserts about an organization.

    ``check`` is a query that passes when it returns zero rows. A statement is delivered
    to agents only while its status is tested or endorsed, and those need a check.
    """

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z][a-z0-9_.-]*$")
    type: StatementType
    level: int = Field(ge=1, le=5)
    statement: str = Field(min_length=1)
    anchors: list[str] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    check: str | None = None
    status: Status = Status.candidate
    found_by: str | None = None
    # When it was true in the organization.
    valid_from: date | None = None
    valid_until: date | None = None
    # When the brain believed it.
    recorded_at: datetime | None = None
    superseded_at: datetime | None = None
    replaces: str | None = None

    @model_validator(mode="after")
    def _deliverable_needs_a_check(self) -> "Statement":
        if self.status in DELIVERABLE and not (self.check and self.check.strip()):
            raise ValueError("a tested or endorsed statement must carry a check")
        return self

    @property
    def deliverable(self) -> bool:
        return self.status in DELIVERABLE
