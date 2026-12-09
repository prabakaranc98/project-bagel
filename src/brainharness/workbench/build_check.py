"""The check for one build task. It is copied into the task's ``tests/`` folder as ``check.py``.

It stands alone: it runs inside the task's container and needs only DuckDB. It deletes the
output folder, runs the script the agent wrote, and compares each output file with a table
computed from the database by the task's reference SQL. An output is a CSV table, or a
chart: a Vega-Lite specification, checked for its mark, its fields and the data inside it. Nothing about the expected result
is stored; it is computed when the check runs.

    BUILD_APP    where the script and its outputs are   (default /app)
    BUILD_DB     the database                           (default /app/data/dabstep.duckdb)
    BUILD_LOGS   where the verdict is written           (default /logs/verifier)
"""

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb


def _key(value) -> str:
    """One form for a key however it was written: 3, 3.0 and "03" are the same month."""
    text = "" if value is None else str(value).strip()
    try:
        number = float(text)
    except ValueError:
        return text
    return str(int(number)) if number == int(number) else repr(number)


def _same(expected, got, rel: float, abs_: float) -> bool:
    if isinstance(expected, str):
        return str(got if got is not None else "").strip() == expected.strip()
    if expected is None:
        return got is None or str(got).strip() == ""
    try:
        return math.isclose(float(got), float(expected), rel_tol=rel, abs_tol=abs_)
    except (TypeError, ValueError):
        return False


def compare(expected: list[dict], got: list[dict], keys: list[str], values: list[str],
            rel: float = 1e-6, abs_: float = 1e-4) -> list[str]:
    """What is wrong with ``got``, as sentences. Empty when the two tables match."""
    if got and (missing := [c for c in keys + values if c not in got[0]]):
        return [f"missing columns: {', '.join(missing)}"]
    want = {tuple(_key(row[k]) for k in keys): row for row in expected}
    have: dict[tuple, dict] = {}
    for row in got:
        key = tuple(_key(row[k]) for k in keys)
        if key in have:
            return [f"more than one row for {dict(zip(keys, key))}"]
        have[key] = row
    problems = []
    if lost := sorted(set(want) - set(have)):
        problems.append(f"{len(lost)} expected rows are missing, for example {dict(zip(keys, lost[0]))}")
    if extra := sorted(set(have) - set(want)):
        problems.append(f"{len(extra)} rows should not be there, for example {dict(zip(keys, extra[0]))}")
    for column in values:
        wrong = [key for key in want if key in have and not _same(want[key][column], have[key][column], rel, abs_)]
        if wrong:
            problems.append(f"{column} is wrong in {len(wrong)} of {len(want)} rows, for example {dict(zip(keys, wrong[0]))}")
    return problems


def read_csv(path: Path) -> list[dict]:
    """A CSV file as rows of text. Types are settled by the comparison, not by a guess here."""
    cursor = duckdb.connect().execute("select * from read_csv(?, header=true, all_varchar=true)", [str(path)])
    names = [d[0] for d in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def chart_problems(chart: dict, output: dict) -> list[str]:
    """What is wrong with the form of a Vega-Lite chart: its mark and the field on each channel."""
    problems = []
    mark = chart.get("mark")
    mark = mark.get("type") if isinstance(mark, dict) else mark
    if mark != output["mark"]:
        problems.append(f"the mark is {mark!r}, not {output['mark']!r}")
    encoding = chart.get("encoding") or {}
    for channel, field in output["encoding"].items():
        found = (encoding.get(channel) or {}).get("field")
        if found != field:
            problems.append(f"{channel} shows {found!r}, not {field!r}")
    if not isinstance((chart.get("data") or {}).get("values"), list):
        problems.append("the data is not written into the chart under data.values")
    return problems


def run(spec: dict, app: Path, database: Path, timeout: int = 600) -> list[dict]:
    """Every check for one task, in order. Later checks are skipped once the script fails."""
    checks: list[dict] = []

    def note(name: str, passed: bool, detail: str = "") -> bool:
        checks.append({"check": name, "passed": passed, "detail": detail})
        return passed

    script = app / spec["script"]
    if not note("the script exists", script.exists(), str(script)):
        return checks
    shutil.rmtree(app / "out", ignore_errors=True)
    try:
        done = subprocess.run([sys.executable, str(script)], cwd=app, capture_output=True, text=True, timeout=timeout)
        ran, detail = done.returncode == 0, (done.stderr or done.stdout)[-600:]
    except subprocess.TimeoutExpired:
        ran, detail = False, f"still running after {timeout} s"
    if not note("the script runs from a clean state", ran, "" if ran else detail):
        return checks

    con = duckdb.connect(str(database), read_only=True)
    for statement in spec.get("setup", []):  # the definitions a reference relies on, as temporary views
        con.execute(statement)
    for output in spec["outputs"]:
        path = app / output["path"]
        if not note(f"{output['path']} was written", path.exists()):
            continue
        cursor = con.execute(output["reference"])
        names = [d[0] for d in cursor.description]
        expected = [dict(zip(names, row)) for row in cursor.fetchall()]
        try:
            if output.get("kind") == "chart":
                chart = json.loads(path.read_text())
                form = chart_problems(chart, output)
                if not note(f"{output['path']} is the chart that was asked for", not form, "; ".join(form)):
                    continue
                got = chart["data"]["values"]
            else:
                got = read_csv(path)
        except Exception as exc:
            note(f"{output['path']} can be read", False, f"{type(exc).__name__}: {exc}")
            continue
        problems = compare(expected, got, output["keys"], output["values"])
        note(f"{output['path']} holds the right {'data' if output.get('kind') == 'chart' else 'table'}",
             not problems, "; ".join(problems))
    return checks


if __name__ == "__main__":
    here = Path(__file__).parent
    app = Path(os.environ.get("BUILD_APP", "/app"))
    logs = Path(os.environ.get("BUILD_LOGS", "/logs/verifier"))
    results = run(json.loads((here / "spec.json").read_text()), app,
                  Path(os.environ.get("BUILD_DB", "/app/data/dabstep.duckdb")))
    passed = bool(results) and all(c["passed"] for c in results)
    logs.mkdir(parents=True, exist_ok=True)
    (logs / "checks.json").write_text(json.dumps(results, indent=2))
    (logs / "reward.txt").write_text("1" if passed else "0")
    for c in results:
        print(("ok   " if c["passed"] else "FAIL ") + c["check"] + (f": {c['detail']}" if c["detail"] and not c["passed"] else ""))
    print("reward:", 1 if passed else 0)
