import json, statistics as st
from pathlib import Path
rows = json.load(open(Path(__file__).with_name("rows.json")))
def group(r):
    return r["run"][-2:] + " " + r["cond"].replace("-more", "")
groups = {}
for r in rows:
    groups.setdefault(group(r), []).append(r)
print("group        n pass bash/task(range) failed rewrites runs/task tools/task manual_read(first step med) describe_calls layer_files_read script_uses_views usd_total")
for g in ["v1 none", "v1 read", "v1 compiled", "v2 none", "v2 read", "v2 compiled"]:
    rs = groups[g]
    n = len(rs)
    bash = [r["bash"] for r in rs]
    print(f"{g:12s} {n} {sum(r['reward']=='1' for r in rs)}/{n} "
          f"{st.mean(bash):.1f}({min(bash)}-{max(bash)}) {sum(len(r['fails']) for r in rs):2d} "
          f"{sum(max(len(r['writes'])-1,0) for r in rs)} {st.mean(len(r['runs']) for r in rs):.2f} "
          f"{st.mean(r['tool_calls'] for r in rs):.1f} "
          f"{sum(r['manual_at'] is not None for r in rs)}/{n}(med {st.median([r['manual_at'] for r in rs if r['manual_at']])}) "
          f"{sum(len(r['other']) for r in rs)} {sum(r['layer_files_at'] is not None for r in rs)}/{n} "
          f"{sum(r['script_layer']['views.sql'] for r in rs)}/{n} {sum(r['usd'] for r in rs):.4f}")
print()
for r in rows:
    if r["run"].endswith("v2"):
        first_write = r["writes"][0] if r["writes"] else None
        print(r["cond"], r["task"], "first pipeline write at tool step", first_write, "of", r["tool_calls"], "model_calls", r["model_calls"], "usd", r["usd"])
