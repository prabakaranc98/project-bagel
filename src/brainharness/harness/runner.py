"""One attempt at one task, end to end.

Every way of doing Discover goes through ``run_discover``: the mechanical baseline and the
agent. Every way of answering a question goes through ``run_inquire``. That is what makes
two attempts comparable: the same probe, the same trace, the same judge and the same record.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..brain.checks import QueryFn
from ..brain.store import Brain
from .adapters.base import EnvironmentAdapter, Profile
from .eval.primitives import Cost, Record, Setting, Task, new_meta
from .trace import TraceRecorder, read_trace, summarize

DiscoverFn = Callable[[Profile, QueryFn, Brain, TraceRecorder], Any]
InquireFn = Callable[[Task, Profile, QueryFn, TraceRecorder], "str | None"]


def new_run_id(label: str, seed: int) -> str:
    return f"{time.strftime('%Y%m%dT%H%M%S')}-{label}-s{seed}-{uuid.uuid4().hex[:6]}"


def run_discover(
    adapter: EnvironmentAdapter,
    task: Task,
    setting: Setting,
    discover: DiscoverFn,
    run_dir: Path | str,
    seed: int = 0,
) -> Record:
    """Probe, discover into a new brain, let the environment judge, and write the record.

    ``run_dir`` receives ``brain/``, ``trace.jsonl`` and ``record.json``. If ``discover``
    raises, the error is written to the trace and to the verdict's details, and whatever
    the brain holds by then is still judged.
    """
    run_dir = Path(run_dir)
    profile = adapter.probe()
    if profile.blockers:
        raise RuntimeError(f"{adapter.name} cannot be used: {'; '.join(profile.blockers)}")
    meta = new_meta(seed, profile.fingerprint)
    brain = Brain.create(run_dir / "brain", name=run_dir.name, environment=adapter.name)
    trace_path = run_dir / "trace.jsonl"

    started = time.perf_counter()
    error: str | None = None
    run_query = adapter.query()
    try:
        with TraceRecorder(trace_path) as trace:
            trace.step(
                "note", "run", task=task.id, setting=setting.name, seed=seed,
                fingerprint=profile.fingerprint, harness_version=meta.harness_version,
            )
            trace.step(
                "note", "profile", engine=profile.engine,
                tables={t.qualified: t.rows for t in profile.tables},
                possible_discovery=profile.possible_discovery(),
            )
            try:
                discover(profile, run_query, brain, trace)
            except Exception as exc:  # a failed run is still a run: keep its trace and score what it left
                error = f"{type(exc).__name__}: {exc}"
                trace.step("note", "error", error=error)
    finally:
        close = getattr(run_query, "close", None)
        if close:
            close()
    seconds = time.perf_counter() - started

    # The judge runs after the builder has finished and is never handed to it.
    verdict = adapter.verify(task, brain)
    if error:
        verdict.details["run_error"] = error
    counts = summarize(read_trace(trace_path))
    record = Record(
        run_id=run_dir.name,
        task=task,
        setting=setting,
        verdict=verdict,
        cost=Cost(
            seconds=round(seconds, 3),
            tool_calls=sum(counts["tool_calls"].values()),
            model_calls=counts["model_calls"],
            tokens_in=counts["tokens_in"],
            tokens_out=counts["tokens_out"],
            usd=counts["usd"],
        ),
        meta=meta,
        trace_path=f"{run_dir.name}/trace.jsonl",
    )
    (run_dir / "record.json").write_text(record.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return record


def run_inquire(
    adapter,
    task: Task,
    setting: Setting,
    inquire: InquireFn,
    run_dir: Path | str,
    seed: int = 0,
    profile: Profile | None = None,
) -> Record:
    """Probe, let the agent answer, let the environment judge the answer, write the record.

    ``run_dir`` receives ``trace.jsonl`` and ``record.json``. If the agent raises, the
    error is kept and the run is judged as having given no answer. ``profile`` saves the
    probe when many tasks run on one environment.
    """
    run_dir = Path(run_dir)
    profile = profile or adapter.probe()
    if profile.blockers:
        raise RuntimeError(f"{adapter.name} cannot be used: {'; '.join(profile.blockers)}")
    meta = new_meta(seed, profile.fingerprint)
    trace_path = run_dir / "trace.jsonl"

    started = time.perf_counter()
    answer: str | None = None
    error: str | None = None
    run_query = adapter.query()
    try:
        with TraceRecorder(trace_path) as trace:
            trace.step(
                "note", "run", task=task.id, setting=setting.name, seed=seed,
                fingerprint=profile.fingerprint, harness_version=meta.harness_version,
            )
            try:
                answer = inquire(task, profile, run_query, trace)
            except Exception as exc:  # a failed run is still a run: keep its trace and its cost
                error = f"{type(exc).__name__}: {exc}"
                trace.step("note", "error", error=error)
    finally:
        close = getattr(run_query, "close", None)
        if close:
            close()
    seconds = time.perf_counter() - started

    # The judge runs after the agent has finished and is never handed to it.
    verdict = adapter.judge(task, answer)
    if error:
        verdict.details["run_error"] = error
    counts = summarize(read_trace(trace_path))
    record = Record(
        run_id=run_dir.name,
        task=task,
        setting=setting,
        verdict=verdict,
        cost=Cost(
            seconds=round(seconds, 3),
            tool_calls=sum(counts["tool_calls"].values()),
            model_calls=counts["model_calls"],
            tokens_in=counts["tokens_in"],
            tokens_out=counts["tokens_out"],
            usd=counts["usd"],
        ),
        meta=meta,
        trace_path=f"{run_dir.name}/trace.jsonl",
    )
    (run_dir / "record.json").write_text(record.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return record
