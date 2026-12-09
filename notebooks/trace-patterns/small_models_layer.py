"""How the layer helps small models: the same measures for every model, without and with the layer.

Development traces and test traces are read by this script only. Test traces give totals
(rule 22): nothing here may change a layer or a prompt, and no single test question is shown.
Calls no model. Usage: uv run python notebooks/trace-patterns/small_models_layer.py
"""
import json
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).with_name("dabstep-questions")))
from analyze import classify, errkind  # noqa: E402  (the same definitions as the first trace pass)

from brainharness.harness.adapters import DabstepAdapter  # noqa: E402
from brainharness.harness.eval import RecordStore, latest  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs"
adapter = DabstepAdapter(ROOT / "data" / "dabstep" / "dabstep.duckdb")
SOURCES = {  # split: (label, records file)
    "development": [("dabstep-dev-models-v3", "records.jsonl"), ("dabstep-dev-v1", "records.rejudged.jsonl"),
                    ("dabstep-dev-layer-v2", "records.jsonl")],
    "test": [("dabstep-test-models-v3", "records.jsonl"), ("dabstep-test-v1", "records.jsonl"),
             ("dabstep-test-layer-v2", "records.jsonl")],
}
KEEP = {"none", "read"}  # conditions; for gpt-6-luna the layer is version 2, for the others version 3
LAYER_FEE = {"payment_fees", "fee_candidates", "payment_context"}
WILD = ["account_type", "aci", "merchant_category_code"]


def null_only(q: str) -> bool:
    """A fee-rule test that reads NULL as 'matches anything' and misses the empty list."""
    n = " ".join(q.lower().split())
    for c in WILD:
        if re.search(rf"\b{c}\s+is\s+null", n) and not re.search(
                rf"(len|length|array_length|cardinality|list_count|array_size|list_length)\s*\(\s*[\w\.]*{c}\s*\)"
                rf"|{c}\s*(=|<>|!=)\s*\[\s*\]|\[\s*\]\s*=\s*[\w\.]*{c}|coalesce\s*\(\s*[\w\.]*{c}", n):
            return True
    return False


def study(record, path: Path) -> dict:
    sqls, errors, described, fee_layer, stopped = [], 0, False, False, None
    for line in open(path):
        s = json.loads(line)
        if s["kind"] == "tool" and s["name"] == "sql":
            sqls.append(s["args"].get("query", ""))
            errors += not s["ok"]
        elif s["kind"] == "brain" and s.get("action") == "describe":
            described = True
        elif s["kind"] == "brain" and s.get("action") == "raw_sql" and s.get("ok", True):
            fee_layer |= bool(set(s.get("layer_datasets") or []) & LAYER_FEE)
        elif s["kind"] == "tool" and s["name"] == "semantic_query":
            fee_layer = True
        elif s["kind"] == "node" and s.get("event") == "end":
            stopped = s.get("stopped")
    kinds = [classify(q) for q in sqls]
    first = next((i for i, k in enumerate(kinds) if k == "aggregate"), None)
    official = adapter.official(record.task, record.verdict.details.get("answer"))
    return {"right": bool(record.verdict.passed), "low": bool(official), "sql": len(sqls), "errors": errors,
            "explore": sum(k in ("schema", "distinct", "sample") for k in kinds), "first_agg": first,
            "described": described, "fee_layer": fee_layer, "null_only": any(null_only(q) for q in sqls),
            "stopped": bool(stopped), "tokens": record.cost.tokens_in, "calls": record.cost.model_calls}


for split, sources in SOURCES.items():
    runs = defaultdict(dict)  # (model, condition) -> task -> facts
    for label, name in sources:
        path = RUNS / label / name
        if not path.exists():
            continue
        for r in latest(RecordStore(path).load()):
            condition, model = r.setting.name.split("/", 1)
            if condition not in KEEP or "run_error" in r.verdict.details or r.setting.name.endswith("/deep"):
                continue
            if label == "dabstep-test-v1" and condition == "read":
                continue  # that run used layer version 0; version 2 is in dabstep-test-layer-v2
            trace = RUNS / label / r.trace_path
            if trace.exists():
                runs[(model, condition)][r.task.id] = study(r, trace)
    print(f"\n==== {split}")
    print(f"{'model':<34}{'cond':<6}{'n':>4} {'right':>6} {'known right':>11} {'sql/q':>6} {'err/q':>6} {'explore':>8} "
          f"{'1st agg':>8} {'stopped':>8} {'describe':>9} {'fee layer':>10} {'NULL-only':>10} {'tokens/q':>9} {'calls':>6}")
    for (model, condition), tasks in sorted(runs.items()):
        f = list(tasks.values())
        n = len(f)
        sql = sum(x["sql"] for x in f)
        firsts = [x["first_agg"] for x in f if x["first_agg"] is not None]
        print(f"{model:<34}{condition:<6}{n:>4} {100 * sum(x['right'] for x in f) / n:5.0f}% {100 * sum(x['low'] for x in f) / n:10.0f}% "
              f"{sql / n:6.1f} {sum(x['errors'] for x in f) / n:6.2f} {100 * sum(x['explore'] for x in f) / max(sql, 1):7.0f}% "
              f"{(st.mean(firsts) if firsts else float('nan')):8.2f} {sum(x['stopped'] for x in f):8d} {sum(x['described'] for x in f):9d} "
              f"{sum(x['fee_layer'] for x in f):10d} {sum(x['null_only'] for x in f):10d} {st.mean(x['tokens'] for x in f):9,.0f} "
              f"{st.mean(x['calls'] for x in f):6.1f}")
    print("\n  where the gain comes from: questions both conditions answered")
    for model in sorted({m for m, _ in runs}):
        a, b = runs.get((model, "none"), {}), runs.get((model, "read"), {})
        common = set(a) & set(b)
        if not common:
            continue
        gained = [t for t in common if b[t]["right"] and not a[t]["right"]]
        lost = [t for t in common if a[t]["right"] and not b[t]["right"]]
        print(f"  {model:<34} on {len(common):>3}: {len(gained):>3} gained, {len(lost):>2} lost. Of the gained, the run with the "
              f"layer used a fee dataset in {sum(b[t]['fee_layer'] for t in gained)}; the run without it had a NULL-only "
              f"wildcard test in {sum(a[t]['null_only'] for t in gained)}, was stopped by a limit in "
              f"{sum(a[t]['stopped'] for t in gained)}, hit an SQL error in {sum(a[t]['errors'] > 0 for t in gained)}")
