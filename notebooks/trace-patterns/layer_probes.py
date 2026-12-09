"""Probes A and B on the ADE layers: discovery quality against what the projects declare, and what
the bridge actually shows the agent. Calls no model; reads no task's tests or solution.

A. For each project and each layer variant (documented, built, programmatic, learned):
   keys and joins against the project's own declarations (`unique` and `relationships` tests, and
   the joins written in model SQL), counted only where both tables exist in the database; and how
   many notes and descriptions state meaning.
B. What the agent sees first: the outline in the first message. Notes on datasets and fields reach
   the agent only through `semantic_describe`. This counts how much of each layer is in the outline.
Usage: uv run python notebooks/trace-patterns/layer_probes.py
"""
import re
from pathlib import Path

import yaml

from brainharness.brain.semantic import load_model, outline
from brainharness.harness.discover.builder import project_facts

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "external" / "harbor" / "ade-bench"
MEANING = re.compile(r"cumulative|running total|additive|snapshot|grain|one row per|fan[- ]?out|duplicate|gap|missing|spine|"
                     r"current_date|today|ref\(|source\(|left join|orphan|deduplicat", re.I)
JOIN_SQL = re.compile(r"\b(\w+)\.\"?(\w+)\"?\s*=\s*(\w+)\.\"?(\w+)\"?")
ALIAS = re.compile(r"(?:ref|source)\(\s*(?:'[^']*'\s*,\s*)?'([^']+)'\s*\)\s*(?:as\s+)?(\w+)?", re.I)


def project_root(db: str) -> Path:
    return next(p.parent / "project" for p in TASKS.glob("*/environment/db_name.txt") if p.read_text().strip() == db)


def declared(root: Path):
    """Keys from unique tests; joins from relationships tests and from equalities between ref'd models in SQL."""
    keys, joins = set(), set()
    for path in root.rglob("*.yml"):
        if {"dbt_packages", "target"} & set(path.parts):
            continue
        try:
            doc = yaml.safe_load(path.read_text()) or {}
        except Exception:
            continue
        if not isinstance(doc, dict):
            continue
        as_list = lambda x: x if isinstance(x, list) else []
        items = as_list(doc.get("models")) + [t for s in as_list(doc.get("sources")) if isinstance(s, dict) for t in as_list(s.get("tables"))]
        for m in items:
            if not isinstance(m, dict):
                continue
            for c in as_list(m.get("columns")):
                if not isinstance(c, dict):
                    continue
                for t in as_list(c.get("tests")) + as_list(c.get("data_tests")):
                    name = t if isinstance(t, str) else next(iter(t), "") if isinstance(t, dict) else ""
                    if name == "unique":
                        keys.add((str(m["name"]).lower(), str(c["name"]).lower()))
                    if name == "relationships" and isinstance(t, dict):
                        to = re.search(r"ref\(\s*'([^']+)'", str(t["relationships"].get("to", "")))
                        if to:
                            joins.add(frozenset([(str(m["name"]).lower(), str(c["name"]).lower()),
                                                 (to.group(1).lower(), str(t["relationships"].get("field", "")).lower())]))
    for path in root.rglob("models/**/*.sql"):
        text = path.read_text(errors="replace")
        aliases = {}
        for model, alias in ALIAS.findall(text):
            aliases[(alias or model).lower()] = model.lower()
        for a, ca, b, cb in JOIN_SQL.findall(text):
            if a.lower() in aliases and b.lower() in aliases and aliases[a.lower()] != aliases[b.lower()]:
                joins.add(frozenset([(aliases[a.lower()], ca.lower()), (aliases[b.lower()], cb.lower())]))
    return keys, joins


def layer_facts(doc: dict):
    tables = {d["name"]: str(d["source"]).rsplit(".", 1)[-1].lower() for d in doc["datasets"]}
    keys = {(tables[d["name"]], k.lower()) for d in doc["datasets"] for k in (d.get("primary_key") or []) if len(d.get("primary_key")) == 1}
    joins = {frozenset([(tables.get(r["from"], r["from"]), c1.lower()), (tables.get(r["to"], r["to"]), c2.lower())])
             for r in doc.get("relationships", []) for c1, c2 in zip(r["from_columns"], r["to_columns"])}
    notes = [str((x.get("ai_context") or {}).get("instructions", "")) for d in doc["datasets"] for x in [d] + d.get("fields", []) if x.get("ai_context")]
    descs = [str(x.get("description", "")) for d in doc["datasets"] for x in [d] + d.get("fields", []) if x.get("description")]
    return set(tables.values()), keys, joins, notes, descs


print("A. discovery quality, against what each project declares (counted where both tables are in the database)")
print(f"{'project':<22}{'layer':<14}{'keys found/declared':>20}{'joins found/declared':>22}{'joins not declared':>20}{'notes':>7}{'meaning':>9}")
for d in sorted((ROOT / "brains" / "ade").iterdir()):
    dkeys, djoins = declared(project_root(d.name))
    for variant in ("documented", "semantic_model", "programmatic", "learned"):
        path = d / f"{variant}.yaml"
        if not path.exists():
            continue
        doc = yaml.safe_load(path.read_text())
        tables, keys, joins, notes, descs = layer_facts(doc)
        kd = {k for k in dkeys if k[0] in tables}
        jd = {j for j in djoins if all(side[0] in tables for side in j)}
        meaning = sum(bool(MEANING.search(t)) for t in notes + descs)
        name = {"semantic_model": "built"}.get(variant, variant)
        print(f"{d.name:<22}{name:<14}{f'{len(keys & kd)}/{len(kd)}':>20}{f'{len(joins & jd)}/{len(jd)}':>22}{len(joins - jd):>20}"
              f"{len(notes):>7}{meaning:>9}")

print("\nB. what the agent sees first: notes and descriptions in the outline, against the whole layer")
print(f"{'project':<22}{'layer':<14}{'notes in layer':>15}{'notes in outline':>17}{'outline chars':>14}")
for d in sorted((ROOT / "brains" / "ade").iterdir()):
    for variant in ("documented", "semantic_model", "programmatic"):
        path = d / f"{variant}.yaml"
        if not path.exists():
            continue
        model = load_model(path)
        text = outline(model)
        if len(text) > 12_000:
            text = outline(model, fields=False)
        doc = yaml.safe_load(path.read_text())
        _, _, _, notes, _ = layer_facts(doc)
        shown = sum(1 for n in notes if n[:60] and n[:60] in text)
        print(f"{d.name:<22}{({'semantic_model': 'built'}).get(variant, variant):<14}{len(notes):>15}{shown:>17}{len(text):>14,}")
