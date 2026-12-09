import json, sys
from pathlib import Path
t = Path(sys.argv[1]); which = set(int(x) for x in sys.argv[2].split(","))
k = 0
for l in open(t / "agent/trace.jsonl"):
    s = json.loads(l)
    if s["kind"] != "tool": continue
    k += 1
    if k in which:
        print(f"----- step {k} ({s['name']}) command:")
        print(s["args"].get("command") or s["args"])
        if len(sys.argv) > 3:
            print(f"----- step {k} result:")
            print(s.get("result"))
