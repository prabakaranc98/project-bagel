"""Our KramaBench variant without the file shortlist: the same questions, data and grader; only the instruction's
list of the 10 or 11 files to use (out of the domain's lake) is replaced by a sentence. It tests whether an agent can
find its own way through a lake, which the shipped tasks do for it. Labelled as ours, never as KramaBench's score.
Only instruction.md is changed; a task's tests and solution are copied untouched and never read.
Usage: uv run python experiments/krama_nohint.py [--domain legal] [--files 131] [--out DIR] [--force]
It refuses to touch a task folder that already exists unless --force is given: a run may be reading it.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
domain, files = arg("--domain", "legal"), arg("--files", "131")
src = ROOT / "external/harbor/kramabench"
dst = Path(arg("--out", str(ROOT / "external/harbor/kramabench-nohint")))
force = "--force" in sys.argv
SHORTLIST = re.compile(r"Under `/app/data`, consider the following files for analysis:\n(?:\* .+\n)+")
dst.mkdir(parents=True, exist_ok=True)
n = 0
for task in sorted(src.glob(f"kramabench-{domain}-*")):
    out = dst / task.name
    if out.exists():
        if not force:
            sys.exit(f"{out} exists; a run may be using it. Pass --out to write elsewhere, or --force.")
        shutil.rmtree(out)
    shutil.copytree(task, out)
    p = out / "instruction.md"
    text, k = SHORTLIST.subn(f"Under `/app/data` there is a data lake of {files} files from the same source. "
                             "Find the files you need.\n", p.read_text(), count=1)
    if k != 1:
        sys.exit(f"{task.name}: no shortlist found; stopping")
    p.write_text(text)
    n += 1
print(f"{n} tasks written to {dst}")
