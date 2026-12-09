"""Traces: one JSON line per step of a run.

A trace is a first-class record, not a debug log. It is what cost accounting, failure
diagnosis and every improvement loop read. See DESIGN.md section 17.

Step kinds:
    node   a graph node started or finished
    model  one model call (tokens_in, tokens_out, usd, ms)
    tool   one tool call (args, ok, error, rows, ms)
    brain  something done with a statement (action, statement, passed)
    note   anything else worth keeping
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

KINDS = ("node", "model", "tool", "brain", "note")
_MAX_TEXT = 8000  # raised from 2,000: the scripts agents wrote were cut, and the analysis could not read them


def _clip(value):
    """Keep traces small: a long string is cut in the middle, with a marker.

    The end is kept as well as the start. An exit code, an error and an answer all sit at
    the end of a text, and a trace that drops them cannot be read for what went wrong.
    """
    if isinstance(value, str) and len(value) > _MAX_TEXT:
        head, tail = _MAX_TEXT * 2 // 3, _MAX_TEXT // 3
        return f"{value[:head]}... [{len(value) - head - tail} more characters] ...{value[-tail:]}"
    if isinstance(value, dict):
        return {k: _clip(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clip(v) for v in value]
    return value


class TraceRecorder:
    """Appends steps to ``trace.jsonl``. Use as a context manager."""

    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._file = self.path.open("a", encoding="utf-8")
        self._i = 0

    def step(self, kind: str, name: str, **fields) -> dict:
        if kind not in KINDS:
            raise ValueError(f"unknown step kind {kind!r}; use one of {KINDS}")
        entry = {
            "i": self._i,
            "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "kind": kind,
            "name": name,
            **_clip(fields),
        }
        self._file.write(json.dumps(entry, default=str) + "\n")
        self._file.flush()
        self._i += 1
        return entry

    def close(self) -> None:
        self._file.close()

    def __enter__(self) -> "TraceRecorder":
        return self

    def __exit__(self, *exc) -> None:
        self.close()


def read_trace(path: Path | str) -> list[dict]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def summarize(steps: list[dict]) -> dict:
    """Counts that every later analysis starts from. No model involved."""
    tools = [s for s in steps if s["kind"] == "tool"]
    models = [s for s in steps if s["kind"] == "model"]
    brain = [s for s in steps if s["kind"] == "brain"]
    calls = Counter(s["name"] for s in tools)
    errors = Counter(s["name"] for s in tools if s.get("ok") is False)
    repeats = Counter(json.dumps([s["name"], s.get("args")], sort_keys=True, default=str) for s in tools)
    return {
        "steps": len(steps),
        "by_kind": dict(Counter(s["kind"] for s in steps)),
        "tool_calls": dict(calls),
        "tool_errors": dict(errors),
        "repeated_tool_calls": sum(n - 1 for n in repeats.values() if n > 1),
        "model_calls": len(models),
        "tokens_in": sum(s.get("tokens_in", 0) for s in models),
        "tokens_out": sum(s.get("tokens_out", 0) for s in models),
        "usd": round(sum(s.get("usd", 0.0) for s in models), 6),
        "tool_ms": round(sum(s.get("ms", 0.0) for s in tools), 1),
        "brain_actions": dict(Counter(s.get("action", "?") for s in brain)),
    }
