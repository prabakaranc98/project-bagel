"""Does a layer make the dbt agent commit sooner and edit wider, and does that cost passes?

Seen in two development traces (quickbooks002, f1010-medium): with a layer the agent described the models, edited
after fewer commands, and either changed more than the ticket asked or settled an ambiguous ticket without looking
at the data. This script tests that pattern on every trial:
  A. by condition: commands before the first edit, files and lines changed;
  B. within a task, passing against failing trials: did failing trials explore less or edit more? Paired by task,
     so task difficulty cancels out. Only tasks with both outcomes count.
Reads traces and each trial's changes.diff; never a task's tests, solution or verifier folder. Calls no model.
Usage: uv run python notebooks/trace-patterns/ade_commitment.py [--runs ade-v1] [--split learning|evaluation|all]
"""
import json
import random
import re
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

from brainharness.harness.eval import RecordStore

ROOT = Path(__file__).resolve().parents[2]
# The same per-trace measures as ade_reasoning.py, copied because that script reports on import.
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


RUNS = ROOT / "runs" / (sys.argv[sys.argv.index("--runs") + 1] if "--runs" in sys.argv else "ade-v1")
which = sys.argv[sys.argv.index("--split") + 1] if "--split" in sys.argv else "all"
splits = json.loads((ROOT / "tasks" / "ade-splits.json").read_text())
keep = set(splits["learning"]) | set(splits["evaluation"]) if which == "all" else set(splits[which])


def diff_size(trial: Path) -> tuple[int, int]:
    """Files and lines the agent changed, from the diff our harness saves after the run."""
    d = trial / "changes.diff"
    if not d.exists():
        return 0, 0
    text = d.read_text(errors="replace").splitlines()
    files = sum(line.startswith("+++ ") for line in text)
    lines = sum((line.startswith("+") or line.startswith("-")) and not line.startswith(("+++", "---")) for line in text)
    return files, lines


trials, seen = [], set()
for r in RecordStore(RUNS / "records.jsonl").load():
    if r.run_id in seen or "run_error" in r.verdict.details or r.task.id not in keep:
        continue
    seen.add(r.run_id)
    trace = RUNS / r.trace_path
    if not trace.exists():
        continue
    f = study(trace)
    f["files"], f["lines"] = diff_size(trace.parent)
    f.update(task=r.task.id, cond=r.setting.name.split("/")[0], passed=bool(r.verdict.passed))
    trials.append(f)

order = [c for c in ("none", "discover", "documented", "built", "learned", "task", "self", "org") if any(t["cond"] == c for t in trials)]
print(f"split: {which}, {len(trials)} trials\n")
print("A. By condition (medians; pass rate for reference)")
print(f"  {'condition':<11}{'trials':>7}{'pass':>7}{'cmds before 1st edit':>22}{'files changed':>15}{'lines changed':>15}")
for c in order:
    ts = [t for t in trials if t["cond"] == c]
    print(f"  {c:<11}{len(ts):>7}{100 * st.mean(t['passed'] for t in ts):>6.0f}%{st.median(t['before_first_write'] for t in ts):>22}"
          f"{st.median(t['files'] for t in ts):>15}{st.median(t['lines'] for t in ts):>15}")


def within(measure: str, group=None) -> None:
    per = defaultdict(lambda: ([], []))
    for t in trials:
        if group and t["cond"] not in group:
            continue
        per[t["task"]][0 if t["passed"] else 1].append(t[measure])
    gaps = [st.mean(p) - st.mean(f) for p, f in per.values() if p and f]
    if len(gaps) < 3:
        print(f"  {measure:<20} too few tasks with both outcomes")
        return
    rng = random.Random(0)
    boots = sorted(st.mean(rng.choice(gaps) for _ in gaps) for _ in range(2000))
    print(f"  {measure:<20} passing minus failing, on {len(gaps):>2} tasks: {st.mean(gaps):+6.1f} [{boots[50]:+.1f}, {boots[1949]:+.1f}]")


for label, group in (("every condition", None), ("no layer only", {"none"}), ("with a layer", set(order) - {"none"})):
    print(f"\nB. Within a task, passing trials minus failing trials ({label})")
    for m in ("before_first_write", "bash", "files", "lines", "layer_reads"):
        within(m, group)
