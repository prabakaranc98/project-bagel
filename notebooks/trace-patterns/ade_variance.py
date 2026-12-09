"""Why are the ADE-bench intervals so wide? Where the spread comes from, read from records only.

Four parts, all on the 33 evaluation tasks:
  A. The noise floor: the same agent in the same condition against itself (attempt 1 against attempt 2).
  B. Which tasks carry the signal: tasks every condition always passes or always fails cannot move a difference.
  C. Our limits: how many trials stopped at a cap (model calls, tool calls, seconds, dollars), and how those did.
  D. Power: the smallest difference 33 tasks can detect at this noise, and what more tasks or attempts would buy.
Reads runs/ade-v1/records.jsonl (verdicts and meters), never a task's tests, solution or verifier folder. Calls no model.
Usage: uv run python notebooks/trace-patterns/ade_variance.py [--runs ade-v2]
"""
import json
import math
import sys
import statistics as st
from collections import defaultdict
from pathlib import Path

from brainharness.harness.eval import RecordStore, paired_bootstrap

ROOT = Path(__file__).resolve().parents[2]
split = json.loads((ROOT / "tasks" / "ade-splits.json").read_text())
EVAL = set(split["evaluation"])
LIMITS = {"model_calls": 40, "tool_calls": 60, "seconds": 540, "usd": 0.15}

RUNS = sys.argv[sys.argv.index("--runs") + 1] if "--runs" in sys.argv else "ade-v1"
records = RecordStore(ROOT / "runs" / RUNS / "records.jsonl").load()
seen, trials = set(), []
for r in records:
    if r.run_id in seen or "run_error" in r.verdict.details or r.task.id not in EVAL:
        continue
    seen.add(r.run_id)
    trials.append(r)

by = defaultdict(lambda: defaultdict(list))        # condition -> task -> [pass per attempt], in run order
for r in sorted(trials, key=lambda r: r.meta.started_at or ""):
    by[r.setting.name.split("/")[0]][r.task.id].append(float(bool(r.verdict.passed)))
order = [c for c in ("none", "discover", "documented", "built", "learned", "task", "self", "org") if c in by]

print("A. The noise floor: one condition against itself, first attempt against second, paired by task")
for c in order:
    two = {t: v for t, v in by[c].items() if len(v) >= 2}
    if len(two) < 10:
        continue
    first = {t: v[0] for t, v in two.items()}
    second = {t: v[1] for t, v in two.items()}
    m, lo, hi = paired_bootstrap(first, second)
    flips = sum(first[t] != second[t] for t in two)
    print(f"  {c:<11} {len(two)} tasks: {flips} flip; second minus first {100 * m:+.1f} points [{100 * lo:+.1f}, {100 * hi:+.1f}]")

print("\nB. Which tasks carry the signal (mean pass in each condition)")
tasks = sorted(EVAL)
rate = {c: {t: (sum(v) / len(v)) for t, v in by[c].items()} for c in order}
always_pass = [t for t in tasks if all(rate[c].get(t, 1.0) == 1.0 for c in order)]
always_fail = [t for t in tasks if all(rate[c].get(t, 0.0) == 0.0 for c in order)]
mixed = [t for t in tasks if t not in always_pass and t not in always_fail]
print(f"  every condition, every attempt passes: {len(always_pass)}")
print(f"  every condition, every attempt fails:  {len(always_fail)}  {', '.join(t.replace('ade-bench-', '') for t in always_fail)}")
print(f"  mixed, the only tasks that can move a difference: {len(mixed)}")
print(f"  {'task':<24}" + "".join(f"{c:>11}" for c in order))
for t in mixed:
    print(f"  {t.replace('ade-bench-', ''):<24}" + "".join(
        f"{(f'{rate[c][t]:.2f}' if t in rate[c] else '-'):>11}" for c in order))
none = by.get("none", {})
within = [t for t in mixed if len(set(none.get(t, []))) > 1]
print(f"  of the mixed tasks, {len(within)} flip within the no-layer condition itself")

print("\nC. Our limits: trials that stopped at a cap, and how they did")
print(f"  {'condition':<11}{'trials':>7}{'at a cap':>10}{'pass at cap':>13}{'pass otherwise':>16}  which caps")
for c in order:
    rs = [r for r in trials if r.setting.name.split("/")[0] == c]
    def capped(r):
        hit = [k for k, v in LIMITS.items() if (getattr(r.cost, k) or 0) >= 0.97 * v]
        return hit
    at = [r for r in rs if capped(r)]
    free = [r for r in rs if not capped(r)]
    which = defaultdict(int)
    for r in at:
        for k in capped(r):
            which[k] += 1
    p = lambda xs: f"{100 * sum(bool(r.verdict.passed) for r in xs) / len(xs):.0f}%" if xs else "-"
    print(f"  {c:<11}{len(rs):>7}{len(at):>10}{p(at):>13}{p(free):>16}  {dict(which)}")

print("\nD. Power: what 33 tasks can detect at this noise")
diffs = []
for c in order[1:]:
    common = sorted(set(rate["none"]) & set(rate[c]))
    diffs.append(st.pstdev([rate[c][t] - rate["none"][t] for t in common]))
sd = st.mean(diffs)
se = sd / math.sqrt(33)
print(f"  spread of a task's difference (condition minus none), mean over conditions: {sd:.2f}")
print(f"  standard error with 33 tasks: {100 * se:.1f} points; half-width of a 95% interval: {100 * 1.96 * se:.1f} points")
print(f"  smallest difference detected 80% of the time: {100 * 2.8 * se:.1f} points")
for n in (33, 66, 132, 264):
    print(f"    with {n:>3} tasks: {100 * 2.8 * sd / math.sqrt(n):.1f} points")

print("\nE. How much of that spread is the same agent flipping on the same task")
# Within-task variance of one attempt, from conditions with two or more attempts: p(1-p) per task, unbiased.
w = []
for c in order:
    for v in by[c].values():
        if len(v) >= 2:
            p = sum(v) / len(v)
            w.append(p * (1 - p) * len(v) / (len(v) - 1))
within = st.mean(w)
observed = st.mean([d ** 2 for d in diffs])
# A difference of two single-attempt conditions carries 2 * within of pure flipping.
real = max(observed - 2 * within, 0.0)
print(f"  variance of one attempt on one task, from flipping alone: {within:.3f}")
print(f"  variance of a task's difference between two conditions, observed: {observed:.3f}")
print(f"  of which flipping (two single attempts): {2 * within:.3f} ({100 * min(2 * within / observed, 1):.0f}%); "
      f"real task-by-condition differences: {real:.3f}")
print("  smallest difference detected 80% of the time, by tasks and attempts per condition:")
print(f"  {'tasks':>8}" + "".join(f"{f'{k} attempts':>12}" for k in (1, 2, 3, 4, 6)))
for n in (33, 48):
    print(f"  {n:>8}" + "".join(f"{100 * 2.8 * math.sqrt((real + 2 * within / k) / n):>11.1f} " for k in (1, 2, 3, 4, 6)))

print("\nF. Room for choosing among attempts (alpha A19's gate): pass@1 against pass@k, per condition")
print(f"  {'condition':<11}{'tasks':>6}{'attempts':>10}{'pass@1':>8}{'pass@k':>8}  (pass@k: any attempt passes; tasks with at least 2 attempts)")
for c in order:
    multi = {t: v for t, v in by[c].items() if len(v) >= 2}
    if not multi:
        continue
    k = min(len(v) for v in multi.values())
    p1 = st.mean(sum(v) / len(v) for v in multi.values())
    pk = st.mean(float(any(v[:k])) for v in multi.values())
    print(f"  {c:<11}{len(multi):>6}{k:>10}{100 * p1:>7.0f}%{100 * pk:>7.0f}%")

print("\nG. Tasks where a layer and no layer differ in the same direction on most attempts (at least 3 each)")
for c in order:
    if c == "none":
        continue
    gains, losses = [], []
    for t in sorted(set(by[c]) & set(by["none"])):
        a, b = by["none"][t], by[c][t]
        if len(a) < 3 or len(b) < 3:
            continue
        d = sum(b) / len(b) - sum(a) / len(a)
        if d >= 0.5:
            gains.append(f"{t.replace('ade-bench-', '')} ({sum(a)}/{len(a)} -> {sum(b)}/{len(b)})")
        elif d <= -0.5:
            losses.append(f"{t.replace('ade-bench-', '')} ({sum(a)}/{len(a)} -> {sum(b)}/{len(b)})")
    print(f"  {c}: gains {len(gains)}, losses {len(losses)}")
    for g in gains:
        print(f"    + {g}")
    for l in losses:
        print(f"    - {l}")
