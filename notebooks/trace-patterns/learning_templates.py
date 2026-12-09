"""Learning experiment, protocol item 8 (EVAL.md section 5.1): is the gain within templates seen in learning?

Many DABstep questions repeat one template with other parameters. Here a question's template is
its text up to the answer guidelines, with numbers, quoted values, merchant names, card schemes,
countries, account types and ACI letters masked. An evaluation question is "seen" when its
template matches a question in a learning batch. Prints totals only (rule 22): it reads question
texts and verdicts, never a trace. Usage: uv run python notebooks/trace-patterns/learning_templates.py
"""
import json
import re
from pathlib import Path

from brainharness.harness.adapters import DabstepAdapter
from brainharness.harness.eval import RecordStore, latest, paired_bootstrap

ROOT = Path(__file__).resolve().parents[2]
LABEL = ROOT / "runs" / "learn-dabstep-1"
adapter = DabstepAdapter(ROOT / "data" / "dabstep" / "dabstep.duckdb")

with adapter._connect() if hasattr(adapter, "_connect") else __import__("duckdb").connect(str(ROOT / "data/dabstep/dabstep.duckdb"), read_only=True) as con:
    merchants = [r[0] for r in con.execute("select distinct merchant from merchants").fetchall()]
    schemes = [r[0] for r in con.execute("select distinct card_scheme from fees").fetchall()]
WORDS = sorted(set(merchants + schemes), key=len, reverse=True)


def template(statement: str) -> str:
    text = statement.split("How to write the answer")[0].strip().lower()
    for w in WORDS:
        text = text.replace(w.lower(), "<name>")
    text = re.sub(r"'[^']*'|\"[^\"]*\"", "<q>", text)
    text = re.sub(r"\b(january|february|march|april|may|june|july|august|september|october|november|december)\b", "<month>", text)
    text = re.sub(r"\b[a-z]{2}\b(?=[ ,.?)])", lambda m: m.group(0) if m.group(0) in {"in", "of", "to", "is", "on", "an", "by", "at", "or", "be", "if", "as", "it", "do", "no", "we"} else "<cc>", text)
    text = re.sub(r"\b(aci|account type|type)\s+[a-z]\b", r"\1 <x>", text)
    text = re.sub(r"\d+([.,]\d+)?%?", "#", text)
    return re.sub(r"\s+", " ", text)


plan = json.loads((LABEL / "plan.json").read_text())
tasks = {t.id: t for split in ("test", "held-out") for t in adapter.tasks(split)}
seen_templates = {template(tasks[i].statement) for batch in plan["learning"] for i in batch}
seen = {i for i in plan["evaluation"] if template(tasks[i].statement) in seen_templates}
print(f"evaluation questions whose template appeared in learning: {len(seen)} of {len(plan['evaluation'])}")


def low(record) -> float:
    if "run_error" in record.verdict.details:
        return 0.0
    return float(bool(adapter.official(record.task, record.verdict.details.get("answer"))))


def high(record) -> float:
    if "run_error" in record.verdict.details:
        return 0.0
    official = adapter.official(record.task, record.verdict.details.get("answer"))
    return float(bool(record.verdict.passed) if official is None else official)


runs = sorted(p.name.removeprefix("eval-") for p in LABEL.glob("eval-*") if (p / "records.jsonl").exists())
# A run that a dropped connection or a rate limit ended is left out, not scored as wrong.
records = {n: [r for r in latest(RecordStore(LABEL / f"eval-{n}" / "records.jsonl").load())
               if "run_error" not in r.verdict.details] for n in runs}
for judge_name, judge in (("low", low), ("high", high)):
    scores = {n: {r.task.id: judge(r) for r in rs} for n, rs in records.items()}
    starts = [n for n in ("round-0", "round-0-again", "round-0-late") if n in scores]
    for n in runs:
        if n.startswith("round-0") or n.endswith(("-again", "-third")):
            continue
        for group_name, group in (("seen", seen), ("unseen", set(plan["evaluation"]) - seen)):
            common = [t for t in group if t in scores[n] and all(t in scores[s] for s in starts)]
            if not common:
                continue
            base = {t: sum(scores[s][t] for s in starts) / len(starts) for t in common}
            mean, lo_, hi_ = paired_bootstrap(base, {t: scores[n][t] for t in common})
            print(f"{judge_name:<4} {n:<10} {group_name:<6} n={len(common):<4} start {sum(base.values()):6.1f}  "
                  f"{n} {sum(scores[n][t] for t in common):5.0f}   difference {100 * mean:+5.1f} [{100 * lo_:+5.1f}, {100 * hi_:+5.1f}]")
