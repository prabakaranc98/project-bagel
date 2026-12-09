"""Read-only analysis of Engineer traces. Usage: python3 analyze.py <repo_root>"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
LAYER_NAMES = ("payment_fees", "fee_candidates", "payment_context")
EXIT = re.compile(r"\[exit code (-?\d+)\]\s*$")


def is_write(cmd):
    """A command that writes or edits /app/pipeline.py."""
    if "pipeline.py" not in cmd:
        return False
    pats = [r">\s*/app/pipeline\.py", r"tee\s+/app/pipeline\.py", r"sed\s+-i[^\n]*pipeline\.py",
            r"open\(\s*['\"]/app/pipeline\.py['\"]\s*,\s*['\"]w", r"\.write_text\(", r"open\(p\s*,\s*['\"]w",
            r"apply_patch", r"perl\s+-pi[^\n]*pipeline\.py", r"cp\s+\S+\s+/app/pipeline\.py"]
    return any(re.search(p, cmd) for p in pats)


def is_run(cmd):
    return bool(re.search(r"python3?\s+/app/pipeline\.py|python3?\s+pipeline\.py", cmd))


def trial_rows(run, cond_dir):
    rows = []
    for t in sorted(cond_dir.iterdir()):
        if not t.is_dir() or not (t / "agent" / "trace.jsonl").exists():
            continue
        steps = [json.loads(l) for l in open(t / "agent" / "trace.jsonl")]
        rec = json.load(open(t / "agent" / "record.json"))
        checks = json.load(open(t / "verifier" / "checks.json")) if (t / "verifier" / "checks.json").exists() else []
        reward = (t / "verifier" / "reward.txt").read_text().strip() if (t / "verifier" / "reward.txt").exists() else "?"
        tools = [s for s in steps if s["kind"] == "tool"]
        bash = [s for s in tools if s["name"] == "bash"]
        other = [s for s in tools if s["name"] != "bash"]
        fails, writes, runs_, manual_at, layer_at, layer_ls_at = [], [], [], None, None, None
        script_layer = {"views.sql": False, **{n: False for n in LAYER_NAMES}}
        load_errors = []
        clipped_writes = 0
        for k, s in enumerate(tools, 1):
            if s["name"] != "bash":
                if layer_at is None:
                    layer_at = k
                continue
            cmd = s["args"].get("command", "")
            res = s.get("result", "") or ""
            m = EXIT.search(res)
            code = int(m.group(1)) if m else None
            if code not in (0, None):
                fails.append((k, code))
            if "manual.md" in cmd and manual_at is None:
                manual_at = k
            if "/app/layer" in cmd and layer_ls_at is None:
                layer_ls_at = k
            if is_write(cmd):
                writes.append(k)
                if "more characters]" in cmd:
                    clipped_writes += 1
                if "views.sql" in cmd:
                    script_layer["views.sql"] = True
                for n in LAYER_NAMES:
                    if n in cmd:
                        script_layer[n] = True
            if is_run(cmd):
                runs_.append(k)
            if "views.sql" in cmd and code not in (0, None):
                load_errors.append((k, code, res[-300:]))
        failed_checks = [c for c in checks if not c.get("passed")]
        rows.append(dict(
            run=run, cond=cond_dir.name, task=rec["task"]["id"].replace("dabstep-build-", ""), trial=t.name,
            reward=reward, usd=rec["cost"]["usd"], model_calls=rec["cost"]["model_calls"],
            tool_calls=len(tools), bash=len(bash), other=[s["name"] for s in other],
            fails=fails, writes=writes, runs=runs_, manual_at=manual_at, semantic_at=layer_at,
            layer_files_at=layer_ls_at, script_layer=script_layer, clipped_writes=clipped_writes,
            load_errors=load_errors, failed_checks=[(c["check"], c["detail"][:160]) for c in failed_checks],
            stopped=rec.get("stopped")))
    return rows


def main():
    out = []
    for run in ("dabstep-build-v1", "dabstep-build-v2"):
        base = ROOT / "runs" / run / "harbor"
        for cond in sorted(base.iterdir()):
            if cond.is_dir():
                out += trial_rows(run, cond)
    json.dump(out, open(Path(__file__).with_name("rows.json"), "w"), indent=1)
    for r in out:
        print(f"{r['run'][-2:]} {r['cond']:13s} {r['task']:24s} R={r['reward']} ${r['usd']:.4f} mc={r['model_calls']:2d} "
              f"tools={r['tool_calls']:2d} bash={r['bash']:2d} other={len(r['other'])} fail={len(r['fails'])} "
              f"writes={len(r['writes'])}(clip {r['clipped_writes']}) runs={len(r['runs'])} manual@{r['manual_at']} "
              f"sem@{r['semantic_at']} layerfiles@{r['layer_files_at']} script_layer={[k for k,v in r['script_layer'].items() if v]} "
              f"stopped={r['stopped']}")


main()
