"""The learning experiment: learn on a few batches, then judge on questions never read.

The questions no tuning has touched are drawn once with a seed into a few learning batches
and one evaluation set. The improver learns only from the learning batches, one round per
batch. Every version of the layer, from the starting one to the last round, is scored on
the same evaluation set; the starting one is scored twice, which measures run-to-run
spread. Learning is shown only if a later round beats the starting layer by more than that.
"""

from __future__ import annotations

import json
import random
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ...brain.semantic import load_model
from ..budget import spent
from ..connect import ReadOnlyDuckDB
from ..eval.primitives import Record, RecordStore, latest
from ..inquire import InquireAgent, model_version
from ..kit.meter import Limits
from ..runner import new_run_id, run_inquire
from .improver import BatchRun, LayerEditor, improve

OVERLAP = {"5", "49", "70", "1305", "1681", "1753"}  # development questions that are also among the 450


def benchmark_tasks(adapter) -> list:
    """DABstep's questions, once each: the 450 less the 5 with a disputed answer."""
    return [t for t in adapter.tasks() if not t.id.startswith("dabstep-dev-") or t.id.removeprefix("dabstep-dev-") in OVERLAP]


def plan(adapter, seed: int, n_batches: int = 3, batch_size: int = 30) -> dict:
    """Learning batches and one fixed evaluation set, drawn once with a seed.

    Both come from the questions no tuning has touched: the test set and the rest, not the
    development questions on which the layer was improved by hand. The improver reads only
    the learning batches. Every version of the layer is scored on the same evaluation set,
    so a rise in score comes from learning and not from easier questions.
    """
    pool = sorted((t for t in benchmark_tasks(adapter) if t.split in ("test", "held-out")), key=lambda t: t.id)
    random.Random(seed).shuffle(pool)
    learning = [pool[i * batch_size:(i + 1) * batch_size] for i in range(n_batches)]
    taken = {t.id for g in learning for t in g}
    return {"seed": seed, "learning": [[t.id for t in g] for g in learning],
            "evaluation": sorted(t.id for t in pool if t.id not in taken)}


def verdict(adapter, record: Record) -> bool:
    """The environment's verdict: the benchmark's own where a public submission gave the same
    answer, our judge's otherwise."""
    if "run_error" in record.verdict.details:
        return False
    official = adapter.official(record.task, record.verdict.details.get("answer"))
    return bool(record.verdict.passed) if official is None else official


def run_batch(adapter, tasks: list, layer_path: Path, model, model_name: str, prices: tuple, out: Path,
              workers: int, budget: float, max_usd_per_task: float, runs_root: Path) -> list[Record]:
    """Answer every question of a set with one layer. Questions already recorded here are skipped."""
    semantic, version = load_model(layer_path), model_version(layer_path)
    limits = Limits(model_calls=30, tool_calls=40, seconds=600.0, usd=max_usd_per_task)
    store = RecordStore(out / "records.jsonl")
    done = {r.task.id for r in store.load() if "run_error" not in r.verdict.details}
    lock = threading.Lock()
    profile = adapter.probe()

    def one(task):
        with lock:
            if spent(runs_root, model_name) + max_usd_per_task > budget:
                return
        agent = InquireAgent(model, semantic, version, layer="read", documents=adapter.documents(), limits=limits,
                             price_in=prices[0], price_out=prices[1])
        record = run_inquire(adapter, task, agent.setting(f"read/{model_name}"), agent,
                             out / new_run_id(task.id, 1), seed=1, profile=profile)
        with lock:
            store.append(record)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(one, [t for t in tasks if t.id not in done]))
    wanted = {t.id for t in tasks}
    return [r for r in latest(store.load()) if r.task.id in wanted]


def train(adapter, db_path: Path, out: Path, start_layer: Path, model, model_name: str, prices: tuple, improver,
          improver_prices: tuple, workers: int, budget: float, max_usd_per_task: float, runs_root: Path, log=print) -> list[dict]:
    """Learn on the learning batches only: answer a batch with the current layer, then let the
    improver edit the layer from that batch. Writes layers/round-0.yaml to round-N.yaml."""
    by_id = {t.id: t for t in benchmark_tasks(adapter)}
    learning = json.loads((out / "plan.json").read_text())["learning"]
    layers = out / "layers"
    layers.mkdir(parents=True, exist_ok=True)
    if not (layers / "round-0.yaml").exists():
        shutil.copy(start_layer, layers / "round-0.yaml")
    open_query = lambda: ReadOnlyDuckDB(db_path)  # noqa: E731
    rounds = []
    for b, ids in enumerate(learning):
        current = layers / f"round-{b}.yaml"
        records = run_batch(adapter, [by_id[i] for i in ids], current, model, model_name, prices, out / f"learn-{b}",
                            workers, budget, max_usd_per_task, runs_root)
        right = sum(verdict(adapter, r) for r in records)
        following = layers / f"round-{b + 1}.yaml"
        if not following.exists():
            runs = [BatchRun(r, out / f"learn-{b}" / r.trace_path, verdict(adapter, r)) for r in records]
            editor = LayerEditor(current, open_query)
            result = improve(improver, editor, runs, open_query, out / f"improve-{b}.trace.jsonl",
                             price_in=improver_prices[0], price_out=improver_prices[1])
            header = (f"# Layer after learning batch {b}, from round {b}. Seed {json.loads((out / 'plan.json').read_text())['seed']}.\n"
                      f"# Admitted edits: {result['admitted']}; refused: {result['refused']}.\n"
                      + "".join(f"#  - {e['summary'][:150]}\n" for e in result["edits"] if e["admitted"]))
            editor.save(following, header)
            (out / f"improve-{b}.json").write_text(json.dumps(result, indent=2, default=str))
        result = json.loads((out / f"improve-{b}.json").read_text())
        rounds.append({"batch": b, "right": right, "answered": len(records), "layer": model_version(current),
                       "admitted": result["admitted"], "refused": result["refused"], "improver_usd": result["usd"]})
        log(f"learning batch {b}: {right} of {len(records)} right with round {b}; "
            f"improver admitted {result['admitted']}, refused {result['refused']} (${result['usd']:.3f})")
    (out / "train.json").write_text(json.dumps(rounds, indent=1))
    return rounds


def evaluate(adapter, out: Path, layer: Path, name: str, model, model_name: str, prices: tuple, workers: int,
             budget: float, max_usd_per_task: float, runs_root: Path) -> dict:
    """Score one layer on the fixed evaluation set. ``name`` labels the run, such as round-0 or round-0-again."""
    by_id = {t.id: t for t in benchmark_tasks(adapter)}
    ids = json.loads((out / "plan.json").read_text())["evaluation"]
    records = run_batch(adapter, [by_id[i] for i in ids], layer, model, model_name, prices, out / f"eval-{name}",
                        workers, budget, max_usd_per_task, runs_root)
    return {"name": name, "layer": model_version(layer), "answered": len(records),
            "right": sum(verdict(adapter, r) for r in records), "usd": round(sum(r.cost.usd for r in records), 4)}
