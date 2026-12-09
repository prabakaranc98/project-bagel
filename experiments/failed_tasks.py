"""List the trials of a run that failed before the agent could work (Harbor exceptions such as a container that
would not start), one file per job, so they can be run again with the same arm and the arms stay balanced.
A trial that ran and was graded is never listed, whatever its score.
Usage: uv run python experiments/failed_tasks.py RUN [--out DIR]     e.g. ade-v2  -> runs/ade-v2/failed/<job>.txt
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
run = sys.argv[1]
out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "runs" / run / "failed"
failed, done = defaultdict(set), defaultdict(set)
for result in (ROOT / "runs" / run / "harbor").glob("*/*/result.json"):
    job, task = result.parent.parent.name, result.parent.name.split("__")[0]
    d = json.loads(result.read_text())
    arm = job.removesuffix("-r")  # a rerun job completes its original
    (failed if (d.get("exception_info") or {}).get("exception_type") else done)[arm].add(task)
out.mkdir(parents=True, exist_ok=True)
for job in sorted(failed):
    todo = sorted(failed[job] - done[job])  # failed and not yet completed by a rerun
    (out / f"{job}.txt").write_text("".join(f"{t}\n" for t in todo))
    print(f"{job}: {len(todo)} to run again")
