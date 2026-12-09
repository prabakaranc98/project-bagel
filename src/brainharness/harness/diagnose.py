"""Reading a trace for trouble. Plain rules, no model. See DESIGN.md section 17.

Each finding names the part of the harness to look at first. A finding is a place to
look, not a verdict: only a rerun with that one part changed shows whether it was the cause.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field

# The parts of the harness a finding can point at. DESIGN.md section 17.1 lists them.
SURFACES = ("prompt", "graph", "tool definition", "tool set", "context", "brain use",
            "model", "sandbox", "budget")


@dataclass(frozen=True)
class Finding:
    detector: str
    look_at: str  # one of SURFACES
    count: int
    message: str
    steps: list[int] = field(default_factory=list)  # the trace steps it is based on


def _call_key(step: dict) -> str:
    return json.dumps([step["name"], step.get("args")], sort_keys=True, default=str)


def repeated_calls(steps: list[dict]) -> list[Finding]:
    """The same tool with the same arguments more than once: the result was not kept."""
    seen: dict[str, list[int]] = {}
    for s in steps:
        if s["kind"] == "tool":
            seen.setdefault(_call_key(s), []).append(s["i"])
    repeats = {k: v for k, v in seen.items() if len(v) > 1}
    if not repeats:
        return []
    extra = sum(len(v) - 1 for v in repeats.values())
    return [Finding(
        "repeated_calls", "context", extra,
        f"{extra} tool calls repeat an earlier call with the same arguments.",
        sorted(i for v in repeats.values() for i in v[1:]),
    )]


def tool_errors(steps: list[dict]) -> list[Finding]:
    """Calls that failed. Many failures of one tool point at how the tool is described."""
    failed = [s for s in steps if s["kind"] == "tool" and s.get("ok") is False]
    out = []
    for name, count in Counter(s["name"] for s in failed).items():
        calls = sum(1 for s in steps if s["kind"] == "tool" and s["name"] == name)
        out.append(Finding(
            "tool_errors", "tool definition", count,
            f"{count} of {calls} calls to {name} failed.",
            [s["i"] for s in failed if s["name"] == name],
        ))
    return out


def error_loops(steps: list[dict], run: int = 3) -> list[Finding]:
    """The same tool failing several times in a row: nothing stopped the retrying."""
    out, streak = [], []
    for s in [s for s in steps if s["kind"] == "tool"] + [None]:
        if s is not None and s.get("ok") is False and (not streak or streak[-1]["name"] == s["name"]):
            streak.append(s)
            continue
        if len(streak) >= run:
            out.append(Finding(
                "error_loops", "graph", len(streak),
                f"{streak[0]['name']} failed {len(streak)} times in a row.",
                [x["i"] for x in streak],
            ))
        streak = [s] if s is not None and s.get("ok") is False else []
    return out


def rejected_proposals(steps: list[dict]) -> list[Finding]:
    """Statements proposed and then failed by their own check."""
    proposed = {s["name"] for s in steps if s["kind"] == "brain" and s.get("action") == "propose"}
    failed = [s for s in steps if s["kind"] == "brain" and s.get("action") == "check"
              and s.get("passed") is False and s["name"] in proposed]
    if not failed:
        return []
    return [Finding(
        "rejected_proposals", "prompt", len(failed),
        f"{len(failed)} of {len(proposed)} proposed statements failed their own check.",
        [s["i"] for s in failed],
    )]


def unfinished(steps: list[dict]) -> list[Finding]:
    """A node that started and never ended: the run stopped inside it."""
    open_nodes: dict[str, int] = {}
    for s in steps:
        if s["kind"] != "node":
            continue
        if s.get("event") == "start":
            open_nodes[s["name"]] = s["i"]
        elif s.get("event") == "end":
            open_nodes.pop(s["name"], None)
    return [Finding("unfinished", "budget", 1, f"{name} started and did not end.", [i])
            for name, i in open_nodes.items()]


def stopped_at_limit(steps: list[dict]) -> list[Finding]:
    """The harness ended the run because a limit was reached."""
    return [Finding("stopped_at_limit", "budget", 1, f"the run ended at the {s.get('limit')}.", [s["i"]])
            for s in steps if s["kind"] == "note" and s["name"] == "limit"]


DETECTORS = (repeated_calls, tool_errors, error_loops, rejected_proposals, unfinished, stopped_at_limit)


def diagnose(steps: list[dict]) -> list[Finding]:
    """Run every detector over one trace."""
    return [finding for detector in DETECTORS for finding in detector(steps)]
