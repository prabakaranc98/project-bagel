"""Which layer every run used, and whether that layer can still be found.

A layer version is the hash of one Ossie file (``model_version``), and every run records the
one it used in ``setting.brain``. A result is only reproducible if that file still exists.
This module finds every layer file we keep, every version a run names, and the versions no
file matches. ``bh layers`` prints them; a test holds the rule.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from .inquire.agent import model_version

# Where layers are kept: our own in brains/, learning rounds and builds in runs/, and the
# layers discovered inside each Harbor trial, kept beside its trace.
LAYER_GLOBS = ("brains/**/*.yaml", "runs/**/layers/*.yaml", "runs/**/agent/semantic_model.yaml",
               # self-discovery: the layer code built in the trial's container, and the one the agent ended with
               "runs/**/agent/documented.yaml", "runs/**/agent/self_layer.yaml")


def layer_files(root: Path) -> dict[str, list[Path]]:
    """Every kept layer file, by its version."""
    out: dict[str, list[Path]] = defaultdict(list)
    for pattern in LAYER_GLOBS:
        for path in sorted(root.glob(pattern)):
            if path.is_file():
                out[model_version(path)].append(path)
    return out


def versions_used(runs: Path) -> Counter:
    """How many runs used each layer version: from our records and Harbor's record.json files."""
    used: Counter = Counter()
    seen: set[str] = set()
    for path in runs.rglob("records.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            key = r.get("run_id") or line[:200]
            brain = (r.get("setting") or {}).get("brain")
            if brain and brain.startswith("semantic:") and key not in seen:
                seen.add(key)
                used[brain] += 1
    for path in runs.rglob("record.json"):
        try:
            r = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        brain = (r.get("setting") or {}).get("brain")
        key = path.parent.parent.name
        if brain and brain.startswith("semantic:") and key not in seen:
            seen.add(key)
            used[brain] += 1
    return used


def unresolved(root: Path) -> dict[str, int]:
    """Layer versions that runs used and no kept file matches, with how many runs used each."""
    files = layer_files(root)
    return {v: n for v, n in versions_used(root / "runs").items() if v not in files}
