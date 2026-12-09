import json, sys, re
from pathlib import Path
root = Path(sys.argv[1]); pat = sys.argv[2]; width = int(sys.argv[3]) if len(sys.argv) > 3 else 220
for t in sorted(root.glob(pat)):
    print("=====", t.relative_to(root))
    k = 0
    for l in open(t / "agent/trace.jsonl"):
        s = json.loads(l)
        if s["kind"] != "tool": continue
        k += 1
        a = s["args"].get("command") or json.dumps(s["args"])
        r = s.get("result", "") or ""
        m = re.search(r"\[exit code (-?\d+)\]\s*$", r)
        print(f"  {k:2d} {s['name'][:9]:9s} exit={m.group(1) if m else '-'} | {a[:width]!r}")
