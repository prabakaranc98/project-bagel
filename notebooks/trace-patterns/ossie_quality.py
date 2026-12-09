"""Every layer we keep, against Apache Ossie: the validator's verdict and portability report at our
pinned commit, and the quality checklist (brainharness.brain.quality). Calls no model.

Needs external/ossie checked out at commit 937eaec (the validator lives there).
Usage: uv run python notebooks/trace-patterns/ossie_quality.py
"""
import glob
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import yaml

from brainharness.brain.quality import checklist, counts, score

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "external" / "ossie" / "validation" / "validate.py"

groups = {
    "DABstep, written by hand (v3)": [ROOT / "brains/dabstep/semantic_model.yaml"],
    "ADE, documented (code + project files)": sorted((ROOT / "brains/ade").glob("*/documented.yaml")),
    "ADE, built by agents (SQL only)": sorted((ROOT / "brains/ade").glob("*/semantic_model.yaml")),
    "ADE, built by agents with programs": sorted((ROOT / "brains/ade").glob("*/programmatic-v1.yaml")),
    "ADE, programs + validate and compile tools": sorted((ROOT / "brains/ade").glob("*/programmatic.yaml")),
    "ADE, learned from traces": sorted((ROOT / "brains/ade").glob("*/learned.yaml")),
    "ADE, one-time by a larger model (Sol)": sorted((ROOT / "brains/ade").glob("*/org-sol.yaml")),
    "ADE, per task after setup": sorted((ROOT / "brains/ade-tasks").glob("*/programmatic.yaml")),
    "ADE, self-discovered by the solver": sorted(Path(p) for p in glob.glob(str(ROOT / "runs/ade-v1/harbor/self-a1/*/agent/self_layer.yaml")))[:12],
}


def validate(paths):
    """Pass or fail for each file, and the portability report's counts, from Ossie's own validator."""
    out = subprocess.run(["uv", "run", "--no-project", str(VALIDATOR), "--report", *map(str, paths)],
                         capture_output=True, text=True, cwd=ROOT / "external" / "ossie")
    text = out.stdout + out.stderr
    passed = len(re.findall(r"Validation PASSED", text))
    failed = len(re.findall(r"Validation FAILED", text))
    warnings = len(re.findall(r"(?i)warning", text))
    extensions = len(re.findall(r"nonportable_extensions: (?!none)", text))
    return passed, failed, warnings, extensions, text


names = None
table = []
for label, paths in groups.items():
    paths = [p for p in paths if p.exists()]
    if not paths:
        continue
    passed, failed, warnings, extensions, _ = validate(paths)
    shares, sizes = defaultdict(list), defaultdict(list)
    scores = []
    for p in paths:
        text = p.read_text()
        doc = yaml.safe_load(text[text.index("version:"):] if not text.startswith("version") and "version:" in text else text)
        for i in checklist(doc):
            if i.share is not None:
                shares[i.name].append(i.share)
        for k, v in counts(doc).items():
            sizes[k].append(v)
        scores.append(score(doc))
        names = names or [i.name for i in checklist(doc)]
    mean = lambda xs: sum(xs) / len(xs) if xs else None
    table.append((label, len(paths), passed, failed, warnings, extensions, mean(scores),
                  {k: mean(v) for k, v in shares.items()}, {k: mean(v) for k, v in sizes.items()}))

print("A. Ossie's validator, at our pinned commit")
print(f"{'layers':<42}{'files':>6}{'passed':>8}{'failed':>8}{'warnings':>10}{'non-portable':>14}{'quality':>9}")
for label, n, p, f, w, x, sc, _, _ in table:
    print(f"{label:<42}{n:>6}{p:>8}{f:>8}{w:>10}{x:>14}{sc:>9.2f}")

print("\nB. The quality checklist: the share of each part that carries what Ossie offers (mean over files)")
short = {"DABstep, written by hand (v3)": "DABstep v3", "ADE, documented (code + project files)": "documented",
         "ADE, built by agents (SQL only)": "built", "ADE, built by agents with programs": "programs",
         "ADE, programs + validate and compile tools": "+tools",
         "ADE, learned from traces": "learned", "ADE, one-time by a larger model (Sol)": "Sol",
         "ADE, per task after setup": "per task", "ADE, self-discovered by the solver": "self"}
print(f"{'item':<36}" + "".join(f"{short[t[0]]:>11}" for t in table))
for item in names:
    row = f"{item:<36}"
    for t in table:
        v = t[7].get(item)
        row += f"{'' if v is None else f'{v:.2f}':>11}"
    print(row)
print(f"{'datasets, mean':<36}" + "".join(f"{t[8]['datasets']:>11.0f}" for t in table))
print(f"{'metrics, mean':<36}" + "".join(f"{t[8]['metrics']:>11.1f}" for t in table))
print(f"{'joins, mean':<36}" + "".join(f"{t[8]['joins']:>11.1f}" for t in table))
