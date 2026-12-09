"""The layer improves from ADE-bench traces: the upgrade stage (DESIGN.md section 21, stage 8) on dbt work.

For each project, an improver reads the learning tasks that were attempted with the agent-built
layer: the ticket, what the agent ran and changed, its last message, and whether Harbor passed it.
It never reads a task's tests, its solution or Harbor's ``verifier/`` folder, and never sees an
expected output. It adds parts to the layer through the builder's tools, so every part passes the
same checks, and a critic may refute them. The result, ``learned.yaml``, is scored on the other
tasks (``tasks/ade-splits.json``, drawn before any agent-built result).
"""

from __future__ import annotations

import json
from pathlib import Path

from langchain_core.tools import StructuredTool

from ..discover.builder import Builder, ProjectFacts, assemble, critic_tools, project_facts, proposer_tools
from ..connect import ReadOnlyDuckDB
from ..kit.agent import build_agent, run_agent
from ..kit.meter import Limits, Meter
from ..kit.middleware import _model_name
from ..trace import TraceRecorder, read_trace

PROMPT = Path(__file__).with_name("prompt_ade.md")
CRITIC_PROMPT = Path(__file__).parents[1] / "discover" / "builder_critic.md"


def digest(trial: Path, instruction: str, limit: int = 2500) -> str:
    """What the improver may know of one attempt. Never the tests, the solution or the verifier."""
    result = json.loads((trial / "result.json").read_text(encoding="utf-8"))
    reward = ((result.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    record = json.loads((trial / "agent" / "record.json").read_text(encoding="utf-8")) if (trial / "agent" / "record.json").exists() else {}
    steps = read_trace(trial / "agent" / "trace.jsonl") if (trial / "agent" / "trace.jsonl").exists() else []
    commands = [str((s.get("args") or {}).get("command") or (s.get("args") or {}).get("names") or "")[:300]
                for s in steps if s.get("kind") == "tool"]
    changes = (trial / "agent" / "changes.diff").read_text(encoding="utf-8") if (trial / "agent" / "changes.diff").exists() else ""
    verdict = "PASSED" if reward == 1.0 else "FAILED" if reward is not None else "NO VERDICT"
    return (f"task {trial.name.split('__')[0]}: {verdict}\nticket: {instruction.strip()[:800]}\n"
            f"last commands:\n- " + "\n- ".join(commands[-6:]) + "\n"
            f"what it changed (start of the diff):\n{changes[:limit]}\n"
            f"its last message: {str(record.get('final') or '')[:600]}\n")


def improve_project(model, layer: Path, db: Path, facts: ProjectFacts, digests: list[str], out: Path,
                    trace_dir: Path, price_in: float | None, price_out: float | None) -> dict:
    """One improver and one critic on one project's layer. Writes learned.yaml and learn.json in ``out``."""
    builder = Builder(layer, db)
    spent = {"usd": 0.0}
    with ReadOnlyDuckDB(db) as run:
        builder._query_fn = run

        def tasks() -> str:
            """The learning tasks attempted with this layer: ticket, commands, changes, last message, verdict."""
            return "\n\n".join(digests)

        tools = proposer_tools(builder, facts, "improver") + [StructuredTool.from_function(tasks)]
        limits = Limits(model_calls=24, tool_calls=50, seconds=600.0, usd=0.12)
        meter = Meter(limits, price_in, price_out)
        with TraceRecorder(trace_dir / "improver.trace.jsonl") as trace:
            graph, mw = build_agent(model, tools, PROMPT.read_text(encoding="utf-8"), meter, trace)
            trace.step("node", "improver", event="start", model=_model_name(model), tasks=len(digests))
            failed = sum("FAILED" in d.split("\n", 1)[0] for d in digests)
            run_agent(graph, f"{len(digests)} learning tasks were attempted with this project's layer; {failed} failed. "
                             "Start with `tasks`.", limits)
            trace.step("node", "improver", event="end", stopped=mw.stopped, parts=len(builder.parts))
        spent["usd"] += meter.usd
        if builder.parts:
            meter = Meter(limits, price_in, price_out)
            with TraceRecorder(trace_dir / "critic.trace.jsonl") as trace:
                graph, mw = build_agent(model, critic_tools(builder, facts), CRITIC_PROMPT.read_text(encoding="utf-8"), meter, trace)
                run_agent(graph, f"The improver added {len(builder.parts)} parts. Start with `parts`.", limits)
            spent["usd"] += meter.usd
    editor, kept = assemble(layer, db, builder.parts)
    editor.save(out / "learned.yaml", f"# Learned from {len(digests)} ADE-bench learning tasks: {len(kept)} parts kept of "
                                      f"{len(builder.parts)}; built on {layer.name}. Alpha A17, stage 8.")
    record = {"tasks": len(digests), "parts": [p.__dict__ for p in builder.parts], "kept": len(kept),
              "refuted": sum(bool(p.refuted) for p in builder.parts), "usd": round(spent["usd"], 4)}
    (out / "learn.json").write_text(json.dumps(record, indent=2, default=str) + "\n", encoding="utf-8")
    return record


def learning_trials(job_dir: Path, learning: list[str]) -> dict[str, Path]:
    """The trial of each learning task in one Harbor job folder."""
    out = {}
    for trial in sorted(job_dir.glob("*__*")):
        config = json.loads((trial / "config.json").read_text(encoding="utf-8"))
        task = Path(config.get("task", {}).get("path") or trial.name.split("__")[0]).name
        if task not in learning or not (trial / "result.json").exists() or not (trial / "agent" / "record.json").exists():
            continue
        result = json.loads((trial / "result.json").read_text(encoding="utf-8"))
        if not result.get("exception_info"):  # a trial cut short, by a timeout or a crash, teaches nothing
            out[task] = trial
    return out


def project_of(tasks_root: Path, task: str) -> str:
    return (tasks_root / task / "environment" / "db_name.txt").read_text().strip()


__all__ = ["digest", "improve_project", "learning_trials", "project_facts", "project_of"]
