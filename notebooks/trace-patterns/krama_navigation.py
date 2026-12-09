"""KramaBench: how agents find their way through a lake of files, with and without a layer. Records and traces only.

Per arm: pass rate on all tasks and on the exactly graded ones; distinct data files the agent touched; how many of
them before it wrote its answer; layer reads (`semantic_describe` calls, or reading /app/layer); tokens and cost.
Paired by task across arms, with 95% intervals. Reads no task's tests or solution. Calls no model.
Usage: uv run python notebooks/trace-patterns/krama_navigation.py [--runs krama-v4] [--tasks external/harbor/kramabench-nohint]
"""
import json
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

from brainharness.harness.eval import RecordStore, paired_bootstrap

ROOT = Path(__file__).resolve().parents[2]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
RUNS = ROOT / "runs" / arg("--runs", "krama-v4")
TASKS = ROOT / arg("--tasks", "external/harbor/kramabench-nohint")
DATA = re.compile(r"/app/data/[^'\"\s|;&)]+(?: [^'\"/|;&)]+)*?\.(?:csv|html|xlsx|json|parquet)", re.I)


def exact(task_dir: Path) -> bool:
    """Exactly graded: the answer type in the task's own fillers says EXACT (not the tests folder)."""
    f = task_dir / "template_fillers.json"
    if not f.exists():
        return False
    d = json.loads(f.read_text())
    return "EXACT" in str(d.get("answer_type") or "")


def study(trace: Path) -> dict:
    steps = [json.loads(line) for line in trace.open()]
    tools = [s for s in steps if s.get("kind") == "tool"]
    files, first_answer = [], None
    for k, s in enumerate(tools):
        cmd = str((s.get("args") or {}).get("command", "")) + " " + json.dumps(s.get("args") or {})
        for f in DATA.findall(cmd):
            if f not in files:
                files.append(f)
        if first_answer is None and "/app/answer.txt" in cmd and re.search(r">|write|open\(", cmd):
            first_answer = len(files)
    reads = sum(s.get("name") == "semantic_describe" for s in tools) + sum(
        "/app/layer" in str((s.get("args") or {}).get("command", "")) for s in tools)
    return {"files": len(files), "files_before_answer": first_answer if first_answer is not None else len(files),
            "layer_reads": reads, "tool_calls": len(tools)}


rows, seen = [], set()
for r in RecordStore(RUNS / "records.jsonl").load():
    if r.run_id in seen or "run_error" in r.verdict.details:
        continue
    seen.add(r.run_id)
    trace = RUNS / r.trace_path
    facts = study(trace) if trace.exists() else {}
    facts.update(arm=r.setting.name.split("/")[0], task=r.task.id, passed=bool(r.verdict.passed),
                 exact=exact(TASKS / r.task.id), tokens=r.cost.tokens_in, usd=r.cost.usd)
    rows.append(facts)

arms = sorted({x["arm"] for x in rows}, key=lambda a: (a != "none", a))
print(f"{'arm':<32}{'trials':>7}{'pass':>7}{'exact':>7}{'files':>7}{'layer reads':>13}{'tokens':>9}{'usd':>8}")
for a in arms:
    xs = [x for x in rows if x["arm"] == a]
    ex = [x for x in xs if x["exact"]]
    med = lambda k: st.median(x.get(k, 0) for x in xs)
    print(f"{a:<32}{len(xs):>7}{100 * st.mean(x['passed'] for x in xs):>6.0f}%"
          f"{(100 * st.mean(x['passed'] for x in ex)) if ex else 0:>6.0f}%{med('files'):>7}{med('layer_reads'):>13}"
          f"{med('tokens'):>9,.0f}{st.mean(x['usd'] or 0 for x in xs):>8.4f}")

by = defaultdict(lambda: defaultdict(list))
for x in rows:
    by[x["arm"]][x["task"]].append(float(x["passed"]))
score = {a: {t: sum(v) / len(v) for t, v in by[a].items()} for a in arms}
print("\npaired by task (mean pass over attempts), 95% intervals:")
for a in arms:
    for b in arms:
        if a < b or a == b:
            continue
for i, a in enumerate(arms):
    for b in arms[i + 1:]:
        m, lo, hi = paired_bootstrap(score[a], score[b])
        print(f"  {b} minus {a}: {100 * m:+.1f} points [{100 * lo:+.1f}, {100 * hi:+.1f}] on {len(set(score[a]) & set(score[b]))} tasks")
