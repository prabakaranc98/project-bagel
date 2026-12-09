"""A sandbox where discovery agents write and run programs, instead of probing one query at a time.

Found in the build traces (2026-12-09): 9 of 10 proposers ran out of their 50 tool calls, spending
221 calls reading files one by one and 164 on single queries, and added only 14 notes and 3
metrics. A program can profile every table at once, test a hypothesis across every group, and be
kept in /work and run again after a change.

Each run is a fresh Docker container: Python with DuckDB, the project's database and dbt files
mounted read-only, no network, one CPU and one gigabyte. Only /work is kept between runs.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

IMAGE = "brainharness-discover:0.1"
DOCKERFILE = "FROM python:3.11-slim\nRUN pip install --no-cache-dir duckdb==1.3.0 pyyaml==6.0.2\nWORKDIR /work\n"
MAX_CHARS = 8000


def ensure_image() -> None:
    """Build the sandbox's image once. It pins the DuckDB that ADE-bench's databases were written with."""
    if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode != 0:
        subprocess.run(["docker", "build", "-t", IMAGE, "-"], input=DOCKERFILE, text=True, check=True, capture_output=True)


def clip(text: str, limit: int = MAX_CHARS) -> str:
    if len(text) <= limit:
        return text
    head, tail = limit * 2 // 3, limit // 3
    return f"{text[:head]}\n... [{len(text) - head - tail} more characters] ...\n{text[-tail:]}"


class PythonSandbox:
    """Runs one program at a time; the program and its output files stay in ``work``."""

    def __init__(self, db_path: Path, project_root: Path, work: Path, timeout: int = 120):
        self.db_path, self.project_root = Path(db_path).resolve(), Path(project_root).resolve()
        self.work = Path(work).resolve()
        self.work.mkdir(parents=True, exist_ok=True)
        self.timeout, self.n = timeout, 0

    def command(self, script: str) -> list[str]:
        return ["docker", "run", "--rm", "--network", "none", "--memory", "1g", "--cpus", "1",
                "-v", f"{self.db_path}:/data/db.duckdb:ro", "-v", f"{self.project_root}:/project:ro",
                "-v", f"{self.work}:/work", IMAGE, "timeout", str(self.timeout), "python", f"/work/{script}"]

    def __call__(self, code: str, name: str = "") -> str:
        self.n += 1
        script = (name.strip().replace("/", "_") or f"step_{self.n:02d}") .removesuffix(".py") + ".py"
        (self.work / script).write_text(code, encoding="utf-8")
        try:
            done = subprocess.run(self.command(script), capture_output=True, text=True, timeout=self.timeout + 30)
        except subprocess.TimeoutExpired:
            return f"[{script}] did not finish within {self.timeout} seconds"
        out = "\n".join(part for part in (done.stdout, done.stderr) if part)
        return clip(f"[{script}, exit code {done.returncode}]\n{out}")
