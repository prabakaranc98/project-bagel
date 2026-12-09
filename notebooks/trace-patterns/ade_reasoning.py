"""How the work changes on ADE-bench with each layer: trial and error, exploration, rework, use of the layer.

For every valid trial on the 33 evaluation tasks, from its trace and its record. Totals only: nothing here
changes a layer, and no task's tests, solution or verifier folder is read. Calls no model.
Usage: uv run python notebooks/trace-patterns/ade_reasoning.py
"""
import json
import re
import statistics as st
from collections import defaultdict
from pathlib import Path

from brainharness.harness.eval import RecordStore

ROOT = Path(__file__).resolve().parents[2]
import sys
RUNS = ROOT / "runs" / (sys.argv[sys.argv.index("--runs") + 1] if "--runs" in sys.argv else "ade-v1")
evaluation = set(json.loads((ROOT / "tasks" / "ade-splits.json").read_text())["evaluation"])
EXIT = re.compile(r"\[exit code (-?\d+)\]\s*$")
DBT_ERR = re.compile(r"ERROR=([1-9]\d*)|Compilation Error|Database Error|Runtime Error|Parser Error", re.I)
WRITE = re.compile(r"(cat\s*>|tee\s|>\s*models/|>\s*/app/models|sed\s+-i|python3?\s+-\s*<<|apply_patch|\bmv\s|\bcp\s)", re.I)


def study(trace: Path) -> dict:
    steps = [json.loads(line) for line in open(trace)]
    tools = [s for s in steps if s.get("kind") == "tool"]
    bash = [s for s in tools if s.get("name") == "bash"]
    failed, dbt_runs, dbt_fail, streak, longest, first_write, writes = 0, 0, 0, 0, 0, None, defaultdict(int)
    for k, s in enumerate(bash):
        cmd = str((s.get("args") or {}).get("command", ""))
        out = str(s.get("result", ""))
        code = EXIT.search(out)
        bad = (code and code.group(1) != "0") or bool(DBT_ERR.search(out))
        failed += bool(bad)
        streak = streak + 1 if bad else 0
        longest = max(longest, streak)
        if re.search(r"\bdbt\s+(run|build|test|compile|parse)", cmd):
            dbt_runs += 1
            dbt_fail += bool(bad)
        if WRITE.search(cmd):
            first_write = k if first_write is None else first_write
            for f in re.findall(r"(models/[\w/]+\.(?:sql|yml))", cmd):
                writes[f] += 1
    return {"bash": len(bash), "failed": failed, "longest_failing": longest, "dbt_runs": dbt_runs, "dbt_fail": dbt_fail,
            "before_first_write": first_write if first_write is not None else len(bash),
            "rewrites": sum(max(0, n - 1) for n in writes.values()),
            "layer_reads": sum(s.get("name") == "semantic_describe" for s in tools) +
                           sum("/app/layer" in str((s.get("args") or {}).get("command", "")) for s in bash)}


by = defaultdict(list)
seen = set()
for r in RecordStore(RUNS / "records.jsonl").load():
    if r.run_id in seen or "run_error" in r.verdict.details or r.task.id not in evaluation:
        continue
    seen.add(r.run_id)
    trace = RUNS / r.trace_path
    if trace.exists():
        facts = study(trace)
        facts.update(passed=bool(r.verdict.passed), tokens=r.cost.tokens_in, calls=r.cost.model_calls)
        by[r.setting.name.split("/")[0]].append(facts)

known = ("none", "discover", "documented", "built", "learned", "task", "self", "org")
order = [c for c in known if c in by] + sorted(c for c in by if c not in known)
cols = [("passed", "pass rate", lambda xs: f"{100 * st.mean(xs):.0f}%"),
        ("bash", "commands", lambda xs: f"{st.mean(xs):.1f}"),
        ("failed", "failed cmds", lambda xs: f"{st.mean(xs):.1f}"),
        ("longest_failing", "longest fail run", lambda xs: f"{st.mean(xs):.1f}"),
        ("dbt_fail", "dbt runs failed", lambda xs: f"{st.mean(xs):.1f}"),
        ("before_first_write", "cmds before 1st edit", lambda xs: f"{st.mean(xs):.1f}"),
        ("rewrites", "file rewrites", lambda xs: f"{st.mean(xs):.1f}"),
        ("layer_reads", "layer reads", lambda xs: f"{st.mean(xs):.1f}"),
        ("tokens", "tokens in, median", lambda xs: f"{st.median(xs):,.0f}")]
print(f"{'condition':<12}{'trials':>7}" + "".join(f"{label:>22}" for _, label, _ in cols))
for c in order:
    rows = by[c]
    print(f"{c:<12}{len(rows):>7}" + "".join(f"{fmt([r[k] for r in rows]):>22}" for k, _, fmt in cols))

print("\nwithin each condition, passed against failed trials (means)")
for c in order:
    good = [r for r in by[c] if r["passed"]]
    bad = [r for r in by[c] if not r["passed"]]
    if good and bad:
        print(f"{c:<12} failed cmds {st.mean(r['failed'] for r in good):.1f} vs {st.mean(r['failed'] for r in bad):.1f}; "
              f"longest fail run {st.mean(r['longest_failing'] for r in good):.1f} vs {st.mean(r['longest_failing'] for r in bad):.1f}; "
              f"commands {st.mean(r['bash'] for r in good):.1f} vs {st.mean(r['bash'] for r in bad):.1f}")
