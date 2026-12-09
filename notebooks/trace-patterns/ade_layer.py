"""ADE-bench under Harbor, without a layer and with one discovered at setup: results, work, and use.

Reads runs/ade-v1 (records from `bh harbor-collect ade-v1` and each trial's trace). Calls no model.
Usage: uv run python notebooks/trace-patterns/ade_layer.py [label]
"""
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

from brainharness.harness.eval import RecordStore, latest, paired_bootstrap

ROOT = Path(__file__).resolve().parents[2]
LABEL = sys.argv[1] if len(sys.argv) > 1 else "ade-v1"
RUNS = ROOT / "runs" / LABEL
records = latest(RecordStore(RUNS / "records.jsonl").load())
by = defaultdict(dict)
for r in records:
    by[r.setting.name.split("/")[0]][r.task.id] = r
conditions = sorted(by)
print(f"{LABEL}: {', '.join(f'{c} {len(by[c])}' for c in conditions)} trials")


def spread(values):
    values = sorted(values)
    q = lambda p: values[min(len(values) - 1, int(p * len(values)))]
    return (f"mean {st.mean(values):9,.0f}  median {st.median(values):9,.0f}  sd {st.pstdev(values):9,.0f}  "
            f"p10 {q(0.1):8,.0f}  p90 {q(0.9):8,.0f}")


print("\n== results")
for c in conditions:
    rs = by[c].values()
    errors = sum("run_error" in r.verdict.details for r in rs)
    levels = Counter((r.task.tags or {}).get("level", "?") for r in rs)
    passed_levels = Counter((r.task.tags or {}).get("level", "?") for r in rs if r.verdict.passed)
    print(f"{c:<9} passed {sum(r.verdict.passed for r in rs):>3} of {len(rs)}  run errors {errors}  "
          + "  ".join(f"{lv} {passed_levels[lv]}/{n}" for lv, n in sorted(levels.items())))
if {"none", "discover"} <= set(conditions):
    a, b = "none", "discover"
    common = sorted(set(by[a]) & set(by[b]))
    m, lo, hi = paired_bootstrap({t: float(by[a][t].verdict.passed) for t in common},
                                 {t: float(by[b][t].verdict.passed) for t in common})
    print(f"{b} minus {a}, on {len(common)} tasks: {100 * m:+.1f} points [{100 * lo:+.1f}, {100 * hi:+.1f}]")
    gained = [t for t in common if by[b][t].verdict.passed and not by[a][t].verdict.passed]
    lost = [t for t in common if by[a][t].verdict.passed and not by[b][t].verdict.passed]
    print(f"  passed only with the layer: {len(gained)}  {gained}")
    print(f"  passed only without it:    {len(lost)}  {lost}")

print("\n== work per task")
for c in conditions:
    rs = list(by[c].values())
    print(f"{c:<9} tokens in   {spread([r.cost.tokens_in for r in rs])}")
    print(f"{'':<9} tokens out  {spread([r.cost.tokens_out for r in rs])}")
    print(f"{'':<9} model calls {spread([r.cost.model_calls for r in rs])}")
    print(f"{'':<9} seconds     {spread([r.cost.seconds for r in rs])}")
    print(f"{'':<9} cost ${sum(r.cost.usd for r in rs):.3f} in all, ${st.mean(r.cost.usd for r in rs):.4f} a task")

print("\n== how the layer was used (traces)")
for c in conditions:
    describe = layer_file = sql_tool = 0
    discovered = []
    for r in by[c].values():
        steps = [json.loads(line) for line in open(RUNS / r.trace_path)]
        tools = [s for s in steps if s["kind"] == "tool"]
        describe += any(s["name"] == "semantic_describe" for s in tools)
        sql_tool += any(s["name"] in ("sql", "semantic_query") for s in tools)
        layer_file += any("/app/layer" in json.dumps(s.get("args", "")) for s in tools)
        discovered += [s for s in steps if s["kind"] == "note" and s["name"] == "discover"]
    print(f"{c:<9} runs that called semantic_describe {describe}, read /app/layer {layer_file}, "
          f"queried through the bridge {sql_tool}, of {len(by[c])}")
    if discovered:
        projects = {}
        for s in discovered:
            projects[s["database"]] = (s["datasets"], s["keys"], s["joins"], s["seconds"])
        print(f"{'':<9} discovered per database (datasets, keys, joins, seconds):")
        for db, v in sorted(projects.items()):
            print(f"{'':<11}{db:<40} {v}")
