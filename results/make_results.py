"""Writes results/index.html: every experiment's result on one page, read from runs/.

Run it again whenever a run finishes:  uv run python results/make_results.py
Calls no model. Numbers marked "recorded" are quoted from EVAL.md; every other number is
computed here from the records under runs/ and the layers under brains/.
"""

from __future__ import annotations

import html
import json
import statistics as st
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from brainharness.config import ROOT
from brainharness.harness.adapters import DabstepAdapter
from brainharness.harness.budget import spent
from brainharness.harness.eval import RecordStore, latest, paired_bootstrap
from brainharness.harness.layers import layer_files, versions_used
from brainharness.harness.learn import verdict

RUNS = ROOT / "runs"
OUT = Path(__file__).with_name("index.html")
GREEN, FERN, CHARCOAL, MUTED, RULE, TINT = "#1F3B2D", "#2F6B2E", "#23261F", "#474b43", "#DFE3D8", "#F1F4EC"
dabstep = DabstepAdapter(ROOT / "data" / "dabstep" / "dabstep.duckdb")


# ----------------------------------------------------------------------------------------
# small pieces of HTML and SVG
# ----------------------------------------------------------------------------------------
def esc(x) -> str:
    return html.escape(str(x))


def table(head: list[str], rows: list[list]) -> str:
    th = "".join(f"<th>{esc(h)}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"


def intervals(rows: list[tuple[str, float, float, float]], lo_v: float, hi_v: float, unit: str = "points") -> str:
    """A dot and its 95% interval for each row; green when the interval is above zero."""
    W, left, right, row = 760, 250, 700, 34
    H = row * len(rows) + 40
    x = lambda v: left + (right - left) * (v - lo_v) / (hi_v - lo_v)
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="max-width:{W}px">']
    out.append(f'<line x1="{x(0)}" y1="6" x2="{x(0)}" y2="{H - 30}" stroke="{MUTED}"/>')
    for v in range(int(lo_v), int(hi_v) + 1, 10):
        out.append(f'<text x="{x(v)}" y="{H - 10}" font-size="11" fill="{MUTED}" text-anchor="middle">{v:+d}</text>')
    for k, (name, m, lo, hi) in enumerate(rows):
        y = 20 + row * k
        colour = FERN if lo > 0 else CHARCOAL
        out.append(f'<text x="{left - 12}" y="{y + 4}" font-size="13" fill="{CHARCOAL}" text-anchor="end">{esc(name)}</text>')
        out.append(f'<line x1="{x(lo)}" y1="{y}" x2="{x(hi)}" y2="{y}" stroke="{colour}" stroke-width="3"/>')
        out.append(f'<circle cx="{x(m)}" cy="{y}" r="6" fill="{colour}"/>')
        out.append(f'<text x="{x(hi) + 8}" y="{y + 4}" font-size="12" fill="{colour}">{m:+.1f} [{lo:+.1f}, {hi:+.1f}]</text>')
    out.append(f'<text x="{(left + right) / 2}" y="{H}" font-size="11" fill="{MUTED}" text-anchor="middle">{unit} against the baseline, 95% interval</text>')
    return "".join(out) + "</svg>"


def dumbbells(rows: list[tuple[str, float, float]]) -> str:
    """Share right without and with the layer, for each row."""
    W, left, right, row = 760, 250, 700, 34
    H = row * len(rows) + 36
    x = lambda v: left + (right - left) * v / 100
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="max-width:{W}px">']
    for v in (0, 25, 50, 75, 100):
        out.append(f'<line x1="{x(v)}" y1="6" x2="{x(v)}" y2="{H - 28}" stroke="{RULE}"/>')
        out.append(f'<text x="{x(v)}" y="{H - 10}" font-size="11" fill="{MUTED}" text-anchor="middle">{v}%</text>')
    for k, (name, a, b) in enumerate(rows):
        y = 20 + row * k
        out.append(f'<text x="{left - 12}" y="{y + 4}" font-size="13" fill="{CHARCOAL}" text-anchor="end">{esc(name)}</text>')
        out.append(f'<line x1="{x(a)}" y1="{y}" x2="{x(b)}" y2="{y}" stroke="#DCE5D6" stroke-width="7"/>')
        out.append(f'<circle cx="{x(a)}" cy="{y}" r="6" fill="{MUTED}"/><circle cx="{x(b)}" cy="{y}" r="6" fill="{FERN}"/>')
        out.append(f'<text x="{x(b) + 10}" y="{y + 4}" font-size="12" fill="{FERN}">{a:.0f}% → {b:.0f}%</text>')
    return "".join(out) + "</svg>"


# ----------------------------------------------------------------------------------------
# the experiments, each computed from its records
# ----------------------------------------------------------------------------------------
def small_models() -> tuple[str, list]:
    rows, chart = [], []
    sources = [("dabstep-test-models-v3", "records.jsonl"), ("dabstep-test-v1", "records.jsonl"), ("dabstep-test-layer-v2", "records.jsonl")]
    by = defaultdict(dict)
    for label, name in sources:
        f = RUNS / label / name
        if not f.exists():
            continue
        for r in latest(RecordStore(f).load()):
            cond, model = r.setting.name.split("/", 1)
            if "run_error" in r.verdict.details or (label == "dabstep-test-v1" and cond == "read"):
                continue
            by[(model, cond)][r.task.id] = (bool(r.verdict.passed), dabstep.official(r.task, r.verdict.details.get("answer")))
    for model in sorted({m for m, _ in by}):
        a, b = by.get((model, "none"), {}), by.get((model, "read"), {})
        common = set(a) & set(b)
        if not common:
            continue
        ra = 100 * sum(a[t][0] for t in common) / len(common)
        rb = 100 * sum(b[t][0] for t in common) / len(common)
        oa = {t: float(a[t][1] if a[t][1] is not None else a[t][0]) for t in common}
        ob = {t: float(b[t][1] if b[t][1] is not None else b[t][0]) for t in common}
        m, lo, hi = paired_bootstrap(oa, ob)
        rows.append([model, len(common), f"{ra:.0f}%", f"{rb:.0f}%", f"{100 * m:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]"])
        chart.append((model, ra, rb))
    return dumbbells(chart) + table(["model", "questions", "no layer", "with the layer", "difference, official where known"], rows), rows


def learning() -> str:
    root = RUNS / "learn-dabstep-1"
    if not (root / "plan.json").exists():
        return "<p>No learning run recorded.</p>"
    names = sorted(p.name[5:] for p in root.glob("eval-*") if (p / "records.jsonl").exists())
    low = {}
    for n in names:
        rs = [r for r in latest(RecordStore(root / f"eval-{n}" / "records.jsonl").load()) if "run_error" not in r.verdict.details]
        low[n] = {r.task.id: float(bool(dabstep.official(r.task, r.verdict.details.get("answer")))) for r in rs}
    starts = [n for n in ("round-0", "round-0-again", "round-0-late") if n in low]
    groups = {"after round 1": ["round-1"], "after round 2": ["round-2"],
              "after round 3 (3 runs)": [n for n in ("round-3", "round-3-again", "round-3-third") if n in low],
              "our hand-made v3": ["hand-v3"]}
    rows = []
    for label, members in groups.items():
        members = [m for m in members if m in low]
        if not members:
            continue
        common = set.intersection(*(set(low[m]) for m in members + starts))
        a = {t: sum(low[s][t] for s in starts) / len(starts) for t in common}
        b = {t: sum(low[m][t] for m in members) / len(members) for t in common}
        m, lo, hi = paired_bootstrap(a, b)
        rows.append((label, 100 * m, 100 * lo, 100 * hi))
    return intervals(rows, -10, 20) + "<p class='note'>Known official verdicts only; against the starting layer run three times; 323 questions the improver never read.</p>"


def ade() -> tuple[str, list]:
    split = json.loads((ROOT / "tasks" / "ade-splits.json").read_text())
    evaluation = set(split["evaluation"])
    seen, by, work = set(), defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for r in RecordStore(RUNS / "ade-v1" / "records.jsonl").load():
        if r.run_id in seen or "run_error" in r.verdict.details:
            continue
        seen.add(r.run_id)
        c = r.setting.name.split("/")[0]
        by[c][r.task.id].append(float(bool(r.verdict.passed)))
        work[c].append(r)
    order = [c for c in ("none", "discover", "documented", "built", "learned", "task", "self") if c in by]
    names = {"none": "no layer", "discover": "found by code at setup", "documented": "project's own docs",
             "built": "built by agents (shipped project)", "learned": "learned from traces",
             "task": "built per task, after setup", "self": "self-discovery, then solve"}
    rows, chart = [], []
    none = {t: sum(v) / len(v) for t, v in by["none"].items() if t in evaluation}
    for c in order:
        t = by[c]
        trials = sum(len(v) for v in t.values())
        rate = 100 * sum(map(sum, t.values())) / trials
        delta = ""
        if c != "none":
            b = {k: sum(v) / len(v) for k, v in t.items() if k in evaluation}
            common = set(none) & set(b)
            if common:
                m, lo, hi = paired_bootstrap({k: none[k] for k in common}, {k: b[k] for k in common})
                delta = f"{100 * m:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] on {len(common)}"
                chart.append((names[c], 100 * m, 100 * lo, 100 * hi))
        rows.append([names[c], len(t), trials, f"{rate:.0f}%", delta, f"{st.median(r.cost.tokens_in for r in work[c]):,.0f}"])
    return (intervals(chart, -25, 30) + table(["condition", "tasks", "valid trials", "pass rate", "vs no layer, evaluation tasks", "tokens in, median"], rows)), rows


def task_layers() -> str:
    rows, total = [], Counter()
    for d in sorted((ROOT / "brains" / "ade-tasks").glob("*")):
        f = d / "build-programmatic.json"
        if f.exists():
            r = json.loads(f.read_text())
            k = Counter(p["kind"] for p in r["parts"] if not p["refuted"])
            total.update({"layers": 1, "parts": sum(k.values()), "notes": k["note"]})
            total["usd"] += r["usd"]
            rows.append([d.name, r["datasets"], sum(k.values()), k["note"], k["join"], k["key"], r["refuted"], f"${r['usd']:.3f}"])
    head = f"<p>{total['layers']} task layers: {total['parts']} parts, {total['notes']} notes, ${total['usd']:.2f}.</p>"
    return head + table(["task", "datasets", "parts kept", "notes", "joins", "keys", "refuted", "cost"], rows)


def money_and_versions() -> str:
    files, used = layer_files(ROOT), versions_used(RUNS)
    missing = [v for v in used if v not in files]
    rows = [["gpt-6-luna", f"${spent(RUNS, 'gpt-6-luna'):.2f}", "$45"],
            ["OpenRouter models together", f"${spent(RUNS, 'x', every_routed_model=True):.2f}", "$12"]]
    return (table(["model", "spent", "cap"], rows) +
            f"<p>{len(used)} layer versions used by {sum(used.values()):,} runs; {len(missing)} cannot be found.</p>")


# ----------------------------------------------------------------------------------------
# the page
# ----------------------------------------------------------------------------------------
def main() -> None:
    small_html, _ = small_models()
    ade_html, _ = ade()
    sections = [
        ("The question", "<p>Does a semantic layer, a checked description of what an organization's data means, make an AI agent better at analytics and data engineering? And can agents build and improve that layer themselves?</p>"),
        ("DABstep, the whole benchmark (recorded)", table(
            ["condition", "right, of 445", "on the 413 never used for tuning"],
            [["no layer", "42–43%", ""], ["layer v0, from the manual", "59–69%", "+17 to +26 points"],
             ["layer v2, after trace fixes", "64–80%", "+22 to +37 points"]]) +
         "<p class='note'>Ranges run from the benchmark's own verdicts to our judge where unknown. Recorded in EVAL.md section 6.2.</p>"),
        ("Small models on the frozen test set", small_html),
        ("A layer that learns from its mistakes", learning()),
        ("ADE-bench: dbt tasks under Harbor", ade_html),
        ("Layers built in each task's container", task_layers()),
        ("Money and layer versions", money_and_versions()),
    ]
    body = "".join(f"<section><h2>{esc(t)}</h2>{h}</section>" for t, h in sections)
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Brain harness: results</title>
<style>
body {{ font-family: Arial, Helvetica, sans-serif; color: {CHARCOAL}; max-width: 980px; margin: 32px auto; padding: 0 20px; }}
h1, h2, th {{ font-family: "DIN Alternate", Arial, sans-serif; color: {GREEN}; }}
h1 {{ font-size: 30px; margin-bottom: 4px; }} h2 {{ font-size: 21px; margin-top: 30px; border-bottom: 2px solid {RULE}; padding-bottom: 4px; }}
table {{ border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 14px; }}
th {{ text-align: left; font-size: 12px; letter-spacing: .08em; text-transform: uppercase; padding: 6px 8px; border-bottom: 2px solid {RULE}; }}
td {{ padding: 6px 8px; border-bottom: 1px solid {RULE}; }}
section {{ background: white; }} .note, .meta {{ color: {MUTED}; font-size: 13px; }}
</style></head><body><h1>Brain harness: results</h1>
<p class="meta">Generated {datetime.now():%Y-%m-%d %H:%M} from runs/ by results/make_results.py. One attempt per question unless stated.</p>
{body}</body></html>"""
    OUT.write_text(page, encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
