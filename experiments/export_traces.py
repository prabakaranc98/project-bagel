"""Export runs/ as a public dataset of agent traces. Calls no model and uses no network.

What it leaves out, and why:
  - Harbor's `verifier/` folders: the benchmarks' grader output (rule 22 keeps them out of our own reading too).
  - Every per-question trace of DABstep's test and held-out questions (413): only the record stays, with pass, score
    and cost, and no answer. DABstep's own answers are unpublished, and rule 22 reads these questions as totals.
    A question counts as closed if any record marks it test or held-out, so the learning batches drawn from the 413
    are closed too, and the improver's reading trace with them.
  - Any folder named `answers` (answers given and expected answers, kept for judge checks), and Python bytecode.
  - The job-level files (logs, results) of any Harbor job that ran a closed question; and in a run whose every
    question is closed, everything but its records.
What it changes: the repository path, the home folder and the user name become <repo>, <home> and <user>.
Archive headers carry no owner, and a fixed time.

Usage: uv run python experiments/export_traces.py OUT            # writes OUT/runs/<run>.tar.gz, OUT/index.jsonl,
                                                                   # OUT/manifest.json, OUT/README.md (the card)
       uv run python experiments/export_traces.py OUT --check    # reads OUT back and fails on anything that leaked
"""
import io
import json
import re
import shutil
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
CLOSED_SPLITS = {"test", "held-out"}
SKIP_PARTS = {"verifier", "__pycache__"}
SKIP_PARTS_ANSWERS = "answers"
SKIP_NAMES = {".DS_Store"}
SKIP_SUFFIXES = {".pyc"}
CLOSED_ONLY = {"learn-dabstep-1/improve-0.trace.jsonl", "learn-dabstep-1/improve-1.trace.jsonl",
               "learn-dabstep-1/improve-2.trace.jsonl"}  # the improver reading closed learning batches
OURS_IN_CLOSED_RUNS = re.compile(r"^learn-dabstep-1/(layers/round-\d\.yaml|improve-\d\.json|plan\.json|train\.json)$")
# the learning loop's own outputs: layer versions, the improver's edits (general notes; it never saw an expected
# answer), and the plan with batch scores. No question's answer or trace is in them.
HOME, USER = str(Path.home()), Path.home().name
SCRUB = [(str(ROOT), "<repo>"), (str(ROOT).replace("&", "%26"), "<repo>"), (str(ROOT).replace("&", "&amp;"), "<repo>"),
         (HOME, "<home>"), (USER, "<user>")]
KEY = re.compile(r"(?<![A-Za-z0-9])(?:sk-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,})")
QID = re.compile(r"(?:^|[-_/])(dabstep-\d+)(?=[-_/]|$)")


def records_in(path):
    """Every record a file holds: one for record.json, one a line for records.jsonl."""
    try:
        if path.name == "record.json":
            rows = [json.loads(path.read_text())]
        elif path.name == "records.jsonl":
            rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        else:
            return []
    except (json.JSONDecodeError, UnicodeDecodeError):
        return []
    return [r for r in rows if isinstance(r, dict)]


def task_of(record):
    t = record.get("task")
    return t if isinstance(t, dict) else {"id": str(t or "")}


def closed_ids():
    ids = set()
    for p in RUNS.rglob("record*.json*"):
        for r in records_in(p):
            t = task_of(r)
            if t.get("split") in CLOSED_SPLITS and str(t.get("id", "")).startswith("dabstep-"):
                ids.add(t["id"])
    return ids


def strip(record):
    """A closed question's record: who ran what, pass, score and cost; no answer, no trace."""
    r = json.loads(json.dumps(record))
    v = r.get("verdict") or {}
    r["verdict"] = {k: v[k] for k in ("passed", "score") if k in v}
    r["withheld"] = True
    return r


def scrub(text):
    for a, b in SCRUB:
        text = text.replace(a, b)
    return text


def closed_root(rel, closed):
    """The trial folder a path belongs to, if that trial is a closed question; else None. The run's own folder
    name is never read as a question (learn-dabstep-1 is a run, not dabstep-1)."""
    parts = rel.split("/")
    for k in range(len(parts) - 1, 1, -1):
        m = QID.search("/" + parts[k - 1])
        if m and m.group(1) in closed:
            return "/".join(parts[:k])
    return None


def closed_layout(closed):
    """Harbor job folders that hold a closed trial, and runs whose every record is a closed question."""
    jobs = set()
    for d in RUNS.rglob("*"):
        if d.is_dir():
            rel = d.relative_to(RUNS).as_posix()
            root = closed_root(rel + "/x", closed)
            if root == rel:
                jobs.add(rel.rsplit("/", 1)[0])
    runs = set()
    for run in RUNS.iterdir():
        ids = [task_of(r).get("id") for p in run.rglob("record*.json*") for r in records_in(p)] if run.is_dir() else []
        if ids and all(i in closed for i in ids):
            runs.add(run.name)
    return jobs, runs


def add(tar, name, data):
    info = tarfile.TarInfo(name)
    info.size, info.mtime, info.mode = len(data), 0, 0o644
    tar.addfile(info, io.BytesIO(data))


def export(out):
    closed = closed_ids()
    closed_jobs, closed_runs = closed_layout(closed)
    (out / "runs").mkdir(parents=True, exist_ok=True)
    index, manifest = {}, {}
    for run in sorted(p for p in RUNS.iterdir() if p.is_dir()):
        kept, left = Counter(), Counter()
        with tarfile.open(out / "runs" / f"{run.name}.tar.gz", "w:gz") as tar:
            for f in sorted(p for p in run.rglob("*") if p.is_file()):
                rel = f.relative_to(run).as_posix()
                full = f"{run.name}/{rel}"
                if SKIP_PARTS & set(rel.split("/")):
                    left["grader output" if "verifier" in rel.split("/") else "bytecode"] += 1
                    continue
                if f.name in SKIP_NAMES or f.suffix in SKIP_SUFFIXES:
                    left["bytecode or system file"] += 1
                    continue
                if SKIP_PARTS_ANSWERS in rel.split("/")[:-1]:
                    left["answers folder"] += 1
                    continue
                if full.rsplit("/", 1)[0] in closed_jobs:
                    left["closed question: job files"] += 1
                    continue
                if run.name in closed_runs and f.name not in ("record.json", "records.jsonl") \
                        and not OURS_IN_CLOSED_RUNS.match(full):
                    left["closed run: not a record"] += 1
                    continue
                if full in CLOSED_ONLY:
                    left["closed question: trace"] += 1
                    continue
                rows = records_in(f)
                for r in rows:
                    t = task_of(r)
                    is_closed = t.get("id") in closed
                    v, c = r.get("verdict") or {}, r.get("cost") or {}
                    s = r.get("setting") if isinstance(r.get("setting"), dict) else {}
                    index[(run.name, r.get("run_id", rel))] = {
                        "run": run.name, "run_id": r.get("run_id"), "task": t.get("id"),
                        "environment": t.get("environment"), "split": t.get("split"),
                        "setting": s.get("name"), "model": (s.get("models") or {}).get("reason"),
                        "attempt": r.get("attempt"), "passed": v.get("passed"), "score": v.get("score"),
                        "tokens_in": c.get("tokens_in"), "tokens_out": c.get("tokens_out"), "usd": c.get("usd"),
                        "seconds": c.get("seconds"), "withheld": is_closed}
                root = closed_root(full, closed)
                if root is not None and f.name != "record.json":
                    if f.name == "records.jsonl":  # a run's own list, inside a closed folder: strip its rows
                        pass
                    else:
                        left["closed question: trace"] += 1
                        continue
                if rows and any(task_of(r).get("id") in closed for r in rows):
                    rows = [strip(r) if task_of(r).get("id") in closed else r for r in rows]
                    text = (json.dumps(rows[0], indent=1) if f.name == "record.json"
                            else "".join(json.dumps(r) + "\n" for r in rows))
                    add(tar, full, scrub(text).encode())
                    kept["closed question: record only"] += 1
                    continue
                data = f.read_bytes()
                try:
                    data = scrub(data.decode("utf-8")).encode("utf-8")
                except UnicodeDecodeError:
                    pass
                add(tar, full, data)
                kept["file"] += 1
        manifest[run.name] = {"kept": dict(kept), "left out": dict(left)}
        print(f"{run.name:34s} kept {sum(kept.values()):6d}  left out {sum(left.values()):6d}")
    (out / "index.jsonl").write_text("".join(json.dumps(r) + "\n" for r in index.values()))
    shutil.copy(ROOT / "experiments" / "traces-card.md", out / "README.md")
    (out / "manifest.json").write_text(json.dumps({"closed questions": len(closed), "runs": manifest}, indent=1))
    print(f"{len(index)} records in index.jsonl; {len(closed)} closed DABstep questions")


def check(out):
    closed, bad = closed_ids(), defaultdict(list)
    closed_jobs, closed_runs = closed_layout(closed)
    needles = [s for s, _ in SCRUB]
    for arc in sorted((out / "runs").glob("*.tar.gz")):
        with tarfile.open(arc) as tar:
            for m in tar.getmembers():
                if m.uname or m.gname or m.uid or m.gid:
                    bad["owner in archive header"].append(m.name)
                parts = m.name.split("/")
                if SKIP_PARTS & set(parts):
                    bad["grader output"].append(m.name)
                if m.name in CLOSED_ONLY or SKIP_PARTS_ANSWERS in parts[:-1] or m.name.rsplit("/", 1)[0] in closed_jobs \
                        or (parts[0] in closed_runs and parts[-1] not in ("record.json", "records.jsonl")
                            and not OURS_IN_CLOSED_RUNS.match(m.name)):
                    bad["left-out path present"].append(m.name)
                text = tar.extractfile(m).read().decode("utf-8", "replace")
                if any(n in text for n in needles) or KEY.search(text):
                    bad["path, user name or key-like string"].append(m.name)
                root = closed_root(m.name, closed)
                if root is not None and parts[-1] not in ("record.json", "records.jsonl"):
                    bad["closed question: file other than its record"].append(m.name)
                if parts[-1] in ("record.json", "records.jsonl"):
                    for line in ([text] if parts[-1] == "record.json" else text.splitlines()):
                        if not line.strip():
                            continue
                        r = json.loads(line)
                        rows = r if isinstance(r, list) else [r]
                        for row in rows:
                            if isinstance(row, dict) and task_of(row).get("id") in closed and \
                                    set((row.get("verdict") or {})) - {"passed", "score"}:
                                bad["closed question: answer in record"].append(m.name)
    for name in ("index.jsonl", "manifest.json", "README.md"):
        p = out / name
        if p.exists() and (any(n in p.read_text() for n in needles) or KEY.search(p.read_text())):
            bad["path, user name or key-like string"].append(name)
    for kind, names in bad.items():
        print(f"FAIL {kind}: {len(names)}, e.g. {names[:3]}")
    print("check passed" if not bad else "check FAILED")
    return not bad


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    if "--check" in sys.argv:
        sys.exit(0 if check(out) else 1)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; choose a new folder")
    export(out)
