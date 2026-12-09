"""Two builds of the ADE layers, one change apart: SQL only, against SQL with a Python sandbox (programs).

Reads brains/ade/<project>/build.json and build-programmatic.json, and the agents' traces under
runs/ade-build/ and runs/ade-build-programmatic/. Calls no model.
Usage: uv run python notebooks/trace-patterns/build_compare.py
"""
import json
import re
from collections import Counter
from pathlib import Path

import yaml

from brainharness.harness.discover.builder import hard_cases, project_facts

ROOT = Path(__file__).resolve().parents[2]
MEANING = re.compile(r"cumulative|running total|additive|snapshot|grain|one row per|fan[- ]?out|duplicate|gap|missing day|spine|"
                     r"current_date|today|ref\(|source\(", re.I)


def project_root(db: str) -> Path:
    tasks = ROOT / "external" / "harbor" / "ade-bench"
    return next(p.parent / "project" for p in tasks.glob("*/environment/db_name.txt") if p.read_text().strip() == db)


def traces(label: str, db: str) -> dict:
    tools, stopped, agents = Counter(), 0, 0
    for t in sorted((ROOT / "runs" / label / db).glob("*.trace.jsonl")):
        steps = [json.loads(line) for line in open(t)]
        agents += 1
        tools.update(s["name"] for s in steps if s["kind"] == "tool")
        end = next((s for s in reversed(steps) if s["kind"] == "node" and s.get("event") == "end"), {})
        stopped += bool(end.get("stopped"))
    return {"tools": tools, "stopped": stopped, "agents": agents}


rows = []
for d in sorted((ROOT / "brains" / "ade").iterdir()):
    db = d.name
    facts = project_facts(project_root(db))
    documented = yaml.safe_load((d / "documented.yaml").read_text())
    names = [x["name"] for x in documented["datasets"]]
    cases = hard_cases(documented, facts, names)
    case_sets = {c.split(":")[0] for c in cases if not c.startswith(("key name", "join", "declared"))}
    for label, record_name in (("ade-build", "build.json"), ("ade-build-programmatic", "build-programmatic.json")):
        if not (d / record_name).exists():
            continue
        r = json.loads((d / record_name).read_text())
        kept = [p for p in r["parts"] if not p["refuted"]]
        kinds = Counter(p["kind"] for p in kept)
        touched = {p["target"].split(".")[0] for p in kept}
        meaning = sum(bool(MEANING.search(p["text"])) for p in kept if p["kind"] in ("note", "describe"))
        t = traces(label, db)
        rows.append((db, "programs" if "programmatic" in label else "sql only", len(kept), r["refuted"], kinds,
                     f"{len(case_sets & touched)}/{len(case_sets)}", meaning, t["stopped"], t["agents"],
                     t["tools"].get("python", 0), t["tools"].get("sql", 0), t["tools"].get("read", 0), r["usd"]))
print(f"{'project':<22}{'build':<10}{'kept':>5}{'refuted':>8}  {'hard cases with a part':>22}{'meaning':>8}{'stopped':>9}"
      f"{'python':>7}{'sql':>5}{'read':>5}{'usd':>8}  kinds")
for r in rows:
    print(f"{r[0]:<22}{r[1]:<10}{r[2]:>5}{r[3]:>8}  {r[5]:>22}{r[6]:>8}{f'{r[7]}/{r[8]}':>9}{r[9]:>7}{r[10]:>5}{r[11]:>5}{r[12]:>8.3f}  {dict(r[4])}")
for build in ("sql only", "programs"):
    sel = [r for r in rows if r[1] == build]
    if sel:
        kinds = sum((r[4] for r in sel), Counter())
        print(f"\n{build}: kept {sum(r[2] for r in sel)}, refuted {sum(r[3] for r in sel)}, meaning-bearing notes and descriptions "
              f"{sum(r[6] for r in sel)}, agents stopped by a limit {sum(r[7] for r in sel)} of {sum(r[8] for r in sel)}, "
              f"${sum(r[12] for r in sel):.3f}; {dict(kinds)}")
