import json, sys, re
from pathlib import Path
root = Path(sys.argv[1])
for run in ("dabstep-build-v1", "dabstep-build-v2"):
    for t in sorted((root / "runs" / run / "harbor").glob("*/dabstep-build-*")):
        tools = [json.loads(l) for l in open(t / "agent/trace.jsonl")]
        tools = [s for s in tools if s["kind"] == "tool"]
        views = sum(1 for s in tools if s["name"] == "bash" and "views.sql" in s["args"].get("command", "") and not re.search(r">\s*/app/pipeline", s["args"].get("command", "")))
        yaml = sum(1 for s in tools if s["name"] == "bash" and "semantic_model.yaml" in s["args"].get("command", ""))
        manual = sum(1 for s in tools if s["name"] == "bash" and "manual.md" in s["args"].get("command", ""))
        fees_json = sum(1 for s in tools if s["name"] == "bash" and "fees.json" in s["args"].get("command", ""))
        clipped = sum(1 for s in tools if (s.get("chars") or 0) > 6000)
        sem = [(s["name"], s["args"].get("names"), s.get("chars"), (s.get("result") or "")[:80].replace("\n", " ")) for s in tools if s["name"] != "bash"]
        print(f"{run[-2:]} {t.parent.name:13s} {t.name.split('__')[0].replace('dabstep-build-',''):24s} views_reads={views} yaml_reads={yaml} manual_cmds={manual} fees_json={fees_json} results_over_6000={clipped}")
        for x in sem: print("     ", x)
