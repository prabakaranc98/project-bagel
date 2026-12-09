"""What has been spent on a model so far, from the records of every run.

A money limit on one run does not stop many runs from adding up. Before a paid run starts,
the caller asks what the records under ``runs/`` already show for that model and compares
it with the cap people set. The meter counts every input token at the full price, with no
discount for cached input, so the figure here is never below the real bill.
"""

from __future__ import annotations

import json
from pathlib import Path


def same_model(a: str, b: str) -> bool:
    """One model under two names: OpenAI's own (gpt-6.2-sol) and OpenRouter's (openai/gpt-6.2-sol)."""
    canon = lambda n: n.split("/", 1)[1] if n.startswith("openai/") else n
    return canon(a) == canon(b)


def spent(runs_dir: Path | str, model: str, every_routed_model: bool = False) -> float:
    """Dollars recorded for one model across every ``record.json`` under ``runs_dir``.

    With ``every_routed_model``, the sum is over every model reached through OpenRouter
    (a name with a slash), because those models share one key and one cap.
    """
    total = 0.0
    for path in Path(runs_dir).rglob("record.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        names = (record.get("setting", {}).get("models") or {}).values()
        if any(same_model(model, n) for n in names) or (every_routed_model and any("/" in n for n in names)):
            total += float(record.get("cost", {}).get("usd") or 0.0)
    return round(total, 6)
