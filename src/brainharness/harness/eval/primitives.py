"""The nouns of evaluation. Each is small and can be saved as JSON.

    Task      one thing to do in one environment
    Setting   exactly what the agent was given: agent, brain, how the brain was used, models,
              and the version of every other part of the harness that can be changed
    Verdict   what the environment's own check said
    Cost      what the attempt used
    RunMeta   seed, environment fingerprint and harness version, so that a changed result
              can be traced to a changed environment or a changed harness
    Record    one attempt: task, setting, verdict, cost, meta and where its trace is
"""

from __future__ import annotations

import functools
import hashlib
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ... import __version__
from ...config import ROOT

Operation = Literal["discover", "engineer", "inquire", "refresh"]
Split = Literal["development", "test", "held-out", "none"]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Task(_Model):
    id: str
    environment: str
    operation: Operation
    statement: str = ""
    split: Split = "none"
    tags: dict[str, str] = Field(default_factory=dict)


class Setting(_Model):
    name: str
    agent: str
    brain: str | None = None  # brain version, or None for no brain
    brain_use: list[str] = Field(default_factory=list)  # push, pull, compile, constrain, verify
    models: dict[str, str] = Field(default_factory=dict)  # role -> model name
    # Every other part of the harness that can be changed, with its version: for example
    # "prompt.plan", "graph", "tools", "tool.sql", "context", "sandbox", "budget".
    surfaces: dict[str, str] = Field(default_factory=dict)


class Verdict(_Model):
    passed: bool | None = None  # None when the task has a score but no pass mark
    score: float | None = None
    details: dict = Field(default_factory=dict)


class Cost(_Model):
    seconds: float = 0.0
    tool_calls: int = 0
    model_calls: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    usd: float = 0.0


class RunMeta(_Model):
    seed: int
    environment_fingerprint: str
    harness_version: str
    started_at: datetime


class Record(_Model):
    run_id: str
    task: Task
    setting: Setting
    attempt: int = 1
    verdict: Verdict
    cost: Cost
    meta: RunMeta
    trace_path: str | None = None


def changed(a: Setting, b: Setting) -> list[str]:
    """Which parts of two settings differ. A fair comparison has exactly one.

    The setting's name is a label and is left out.
    """
    parts: list[str] = []
    if a.agent != b.agent:
        parts.append("agent")
    if a.brain != b.brain:
        parts.append("brain")
    if sorted(a.brain_use) != sorted(b.brain_use):
        parts.append("brain_use")
    for label, x, y in (("model", a.models, b.models), ("surface", a.surfaces, b.surfaces)):
        parts += [f"{label}.{key}" for key in sorted(set(x) | set(y)) if x.get(key) != y.get(key)]
    return parts


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


@functools.lru_cache(maxsize=1)
def harness_version() -> str:
    """Package version plus the git commit, plus a mark when the code differs from that commit.

    Two runs made from one commit with different uncommitted code must not carry the same
    version. The mark is a short hash of every uncommitted change under ``src/`` and
    ``brains/``: edits to tracked files, and the contents of files not yet tracked.

    It is worked out once for each process, when the code is loaded. A long run keeps the
    code it started with, so its records must keep one version even if a file is edited
    while it runs. Found on the test run: its records carried three marks for one code.
    """
    commit = _git("rev-parse", "--short", "HEAD").strip()
    if not commit:
        return __version__
    edits = _git("diff", "HEAD", "--", "src", "brains")
    new_files = sorted(_git("ls-files", "--others", "--exclude-standard", "--", "src", "brains").split())
    if not edits and not new_files:
        return f"{__version__}+{commit}"
    digest = hashlib.sha256(edits.encode())
    for name in new_files:
        try:
            digest.update(name.encode() + (ROOT / name).read_bytes())
        except OSError:
            continue
    return f"{__version__}+{commit}.changed-{digest.hexdigest()[:8]}"


def new_meta(seed: int, environment_fingerprint: str) -> RunMeta:
    return RunMeta(
        seed=seed,
        environment_fingerprint=environment_fingerprint,
        harness_version=harness_version(),
        started_at=datetime.now(timezone.utc).replace(microsecond=0),
    )


def latest(records: list[Record]) -> list[Record]:
    """One record for each setting, task and attempt: the last one written.

    A run that failed for a reason outside the agent, such as a dropped connection, is run
    again. Both records stay in the file, and only the later one is counted.
    """
    kept: dict[tuple[str, str, int], Record] = {}
    for record in records:
        kept[(record.setting.name, record.task.id, record.attempt)] = record
    return list(kept.values())


class RecordStore:
    """Records as JSON lines in one file. Append-only."""

    def __init__(self, path: Path | str):
        self.path = Path(path)

    def append(self, record: Record) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(record.model_dump_json() + "\n")

    def load(self) -> list[Record]:
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()
        return [Record.model_validate_json(line) for line in lines if line.strip()]
