"""ADE-bench across conditions and attempts: pass rates, paired differences, noise, work.

Every trial under runs/ade-v1/harbor/<job>/ is one attempt. The condition is the first part of
the setting's name (none, discover, documented, built, programmatic, learned). A task's score in
a condition is its mean pass over the attempts there. Differences are paired by task, with a
95% interval from resampling tasks. A run that ended in an error is left out. Calls no model.
Usage: uv run python notebooks/trace-patterns/ade_attempts.py [--tasks evaluation] [--runs ade-v2]
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

from brainharness.harness.eval import RecordStore, paired_bootstrap

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs" / (sys.argv[sys.argv.index("--runs") + 1] if "--runs" in sys.argv else "ade-v1")
only = None
if "--tasks" in sys.argv:
    split = json.loads((ROOT / "tasks" / "ade-splits.json").read_text())
    only = set(split[sys.argv[sys.argv.index("--tasks") + 1]])

records = RecordStore(RUNS / "records.jsonl").load()
seen = set()
by = defaultdict(lambda: defaultdict(list))  # condition -> task -> [passed per attempt]
work = defaultdict(list)
for r in records:
    if r.run_id in seen or "run_error" in r.verdict.details or (only and r.task.id not in only):
        continue
    seen.add(r.run_id)
    condition = r.setting.name.split("/")[0]
    by[condition][r.task.id].append(float(bool(r.verdict.passed)))
    work[condition].append(r)

known = ("none", "discover", "documented", "built", "programmatic", "learned", "task", "self", "org", "lake")
order = [c for c in known if c in by] + sorted(c for c in by if c not in known)
print(f"{'condition':<13}{'tasks':>6}{'trials':>7}{'pass rate':>10}{'tasks passed every time':>25}{'flip between attempts':>23}"
      f"{'tokens in, median':>19}{'usd a trial':>12}")
for c in order:
    tasks = by[c]
    trials = sum(len(v) for v in tasks.values())
    rate = sum(sum(v) for v in tasks.values()) / trials
    every = sum(all(v) for v in tasks.values())
    multi = [v for v in tasks.values() if len(v) > 1]
    flips = sum(len(set(v)) > 1 for v in multi)
    rs = work[c]
    print(f"{c:<13}{len(tasks):>6}{trials:>7}{100 * rate:>9.1f}%{every:>25}{f'{flips} of {len(multi)}':>23}"
          f"{st.median(r.cost.tokens_in for r in rs):>19,.0f}{st.mean(r.cost.usd for r in rs):>12.4f}")

print("\npaired by task (mean pass over attempts), with 95% intervals:")
PAIRS = [("none", "discover"), ("none", "documented"), ("none", "built"), ("documented", "built"),
         ("built", "programmatic"), ("built", "learned"), ("none", "programmatic"), ("none", "learned"),
         ("none", "task"), ("none", "self"), ("built", "task"), ("task", "self"), ("documented", "self"),
         ("none", "org"), ("documented", "org"), ("built", "org"), ("none", "lake")]
other = [c for c in order if c not in known]
PAIRS += [(order[0], c) for c in other if c != order[0]] + [(x, y) for i, x in enumerate(other) for y in other[i + 1:]
                                                             if x != order[0]]
for a, b in PAIRS:
    if a in by and b in by:
        A = {t: sum(v) / len(v) for t, v in by[a].items()}
        B = {t: sum(v) / len(v) for t, v in by[b].items()}
        common = set(A) & set(B)
        if common:
            m, lo, hi = paired_bootstrap({t: A[t] for t in common}, {t: B[t] for t in common})
            print(f"  {b} minus {a}, on {len(common)} tasks: {100 * m:+.1f} points [{100 * lo:+.1f}, {100 * hi:+.1f}]")
