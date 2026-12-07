"""A brain on disk: one folder, one YAML file per statement. See BRAIN.md section 4."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import yaml

from .schema import SCHEMA_VERSION, Statement, StatementType, Status


class BrainError(RuntimeError):
    pass


class _Dumper(yaml.SafeDumper):
    """Writes multi-line strings, such as checks, in block style so they stay readable."""


def _str_representer(dumper: yaml.SafeDumper, value: str):
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


_Dumper.add_representer(str, _str_representer)


class Brain:
    """Reads and writes the statements of one brain folder."""

    def __init__(self, root: Path | str):
        self.root = Path(root)

    @property
    def manifest_path(self) -> Path:
        return self.root / "manifest.yaml"

    @property
    def statements_dir(self) -> Path:
        return self.root / "statements"

    @classmethod
    def create(cls, root: Path | str, name: str, environment: str) -> "Brain":
        brain = cls(root)
        if brain.manifest_path.exists():
            raise BrainError(f"a brain already exists at {brain.root}")
        brain.statements_dir.mkdir(parents=True, exist_ok=True)
        manifest = {
            "name": name,
            "schema_version": SCHEMA_VERSION,
            "environment": environment,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        brain.manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
        return brain

    @classmethod
    def open(cls, root: Path | str) -> "Brain":
        brain = cls(root)
        if not brain.manifest_path.exists():
            raise BrainError(f"no manifest.yaml in {brain.root}")
        found = brain.manifest().get("schema_version")
        if found != SCHEMA_VERSION:
            raise BrainError(f"brain uses schema {found!r}; this code reads {SCHEMA_VERSION!r}")
        return brain

    def manifest(self) -> dict:
        return yaml.safe_load(self.manifest_path.read_text(encoding="utf-8")) or {}

    def _path(self, statement: Statement) -> Path:
        return self.statements_dir / statement.type.value / f"{statement.id}.yaml"

    def _find(self, statement_id: str) -> Path | None:
        matches = sorted(self.statements_dir.glob(f"*/{statement_id}.yaml"))
        return matches[0] if matches else None

    def put(self, statement: Statement) -> Path:
        """Write a statement. An id is unique across types."""
        path = self._path(statement)
        old = self._find(statement.id)
        if old is not None and old != path:
            old.unlink()
        path.parent.mkdir(parents=True, exist_ok=True)
        data = statement.model_dump(mode="json", exclude_none=True)
        path.write_text(
            yaml.dump(data, Dumper=_Dumper, sort_keys=False, allow_unicode=True), encoding="utf-8"
        )
        return path

    def __contains__(self, statement_id: str) -> bool:
        return self._find(statement_id) is not None

    def get(self, statement_id: str) -> Statement:
        path = self._find(statement_id)
        if path is None:
            raise BrainError(f"no statement {statement_id!r} in {self.root}")
        return Statement.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))

    def all(
        self, status: Status | None = None, type: StatementType | None = None
    ) -> list[Statement]:
        out = []
        for path in sorted(self.statements_dir.glob("*/*.yaml")):
            statement = Statement.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
            if status is not None and statement.status != status:
                continue
            if type is not None and statement.type != type:
                continue
            out.append(statement)
        return sorted(out, key=lambda s: s.id)

    def deliverable(self) -> list[Statement]:
        """The statements an agent may be given: tested or endorsed."""
        return [s for s in self.all() if s.deliverable]

    def __len__(self) -> int:
        return sum(1 for _ in self.statements_dir.glob("*/*.yaml"))
