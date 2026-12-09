"""Rule 23 on one layer file: does it load, pass Apache's validator, and convert?

A semantic layer, in our sense (``AGENTS.md`` rule 23), is an Apache Ossie file that

1. LOAD: loads with Ossie's own Python library (``brain.semantic.load_model``);
2. VALIDATE: passes Apache's validator, ``validation/validate.py --report`` in our checkout
   of Ossie at the pinned commit (``external/ossie``);
3. CONVERT: converts to another format whose own tool accepts it. Here the format is dbt's
   semantic models and metrics, written by our emitter (``bridge.dbt_yaml.emit``, with a
   row-count metric per model), and the tools are ``dbt parse`` and ``mf validate-configs
   --skip-dw``. They run in a throwaway uv environment (``DBT_TOOLS``), never as a project
   dependency.

Step 3 needs a dbt project. Either an existing one, copied to a temporary folder first so the
original is never written, or a lake of CSV and Parquet files, for which we write a minimal
dbt project: one model per file, named as ``discover/lake.py`` names its views, so the names
match the layer's datasets. With neither, step 3 is "not run", never passed. A layer with any
step not passed is a draft.

Calls no model. Steps 2 and 3 run outside tools as subprocesses, through a ``run`` function
that tests replace. ``--skip-dw`` means MetricFlow's checks against the warehouse are not run:
the data is not queried, only the semantic manifest is checked.
"""

from __future__ import annotations

import collections
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

import yaml

from ..brain.semantic import load_model
from ..config import ROOT
from .bridge.dbt_yaml import SEMANTIC_FILE, emit

PASS, FAIL, NOT_RUN = "PASS", "FAIL", "NOT RUN"
STEPS = ("LOAD", "VALIDATE", "CONVERT")

OSSIE = ROOT / "external" / "ossie"
VALIDATOR = "validation/validate.py"
# The versions the integration check of 2026-12-09 used; ADE-bench pins dbt-core 1.10.
DBT_TOOLS = ["uv", "run", "--no-project", "--python", "3.11",
             "--with", "dbt-core==1.10.11", "--with", "dbt-duckdb==1.9.3",
             "--with", "duckdb==1.3.0", "--with", "dbt-metricflow==0.10.1"]
EMIT_DIR = "ossie_semantic"  # under the project's first model path
LAKE_PROJECT = "lake"
TIMEOUT = 900

Run = Callable[[list[str], Path, dict], tuple[int, str]]
NOT_STARTED, TIMED_OUT = 127, 124  # the tool never gave a verdict: the step is not run, never passed


def run_command(cmd: list[str], cwd: Path, env: dict | None = None, timeout: int = TIMEOUT) -> tuple[int, str]:
    """Run one outside tool. Returns its exit code and its output, stdout then stderr."""
    try:
        out = subprocess.run(cmd, cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True,
                             text=True, timeout=timeout)
    except FileNotFoundError as exc:
        return NOT_STARTED, f"could not start {cmd[0]}: {exc}"
    except subprocess.TimeoutExpired:
        return TIMED_OUT, f"timed out after {timeout} s"
    return out.returncode, out.stdout + out.stderr


def _no_verdict(code: int) -> bool:
    return code in (NOT_STARTED, TIMED_OUT)


@dataclass
class Step:
    name: str
    status: str
    summary: str
    notes: list[str] = field(default_factory=list)
    details: dict = field(default_factory=dict)


@dataclass
class Check:
    layer: str
    target: str
    steps: list[Step]

    @property
    def verdict(self) -> str:
        return "semantic layer" if all(s.status == PASS for s in self.steps) else "draft"

    def to_dict(self) -> dict:
        return {"layer": self.layer, "target": self.target, "verdict": self.verdict,
                "steps": [asdict(s) for s in self.steps]}


# ---------------------------------------------------------------- reading tool output

_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_QUOTED = re.compile(r"`[^`]*`|'[^']*'|\"[^\"]*\"")


def _clean(text: str) -> list[str]:
    """Lines without colour codes or dbt's leading clock time."""
    lines = []
    for line in _ANSI.sub("", text).splitlines():
        line = re.sub(r"^\d\d:\d\d:\d\d\s+", "", line).rstrip()
        if line.strip():
            lines.append(line)
    return lines


def kind(message: str) -> str:
    """A message with its names and numbers blanked, so that like errors count together."""
    text = re.sub(r"\d+", "N", _QUOTED.sub("…", message))
    return " ".join(text.split())[:160]


_PORTABLE = re.compile(r"^\s*(Fields|Metrics): (\d+), by most portable form: OSSIE_SQL_2026 (\d+), "
                       r"ANSI_SQL (\d+), other (\d+)")


def read_validator(code: int, text: str) -> dict:
    """The verdict, errors, warnings and portability counts from Apache's validator, one file."""
    lines = _clean(text)
    failed = re.search(r"Validation FAILED with (\d+) error", text)
    passed = "Validation PASSED" in text
    errors = [ln.strip() for ln in lines if re.match(r"^\s*\[\w+\]", ln) and "] Warning:" not in ln]
    warnings = [ln.strip() for ln in lines if "] Warning:" in ln]
    portability = {}
    for ln in lines:
        m = _PORTABLE.match(ln)
        if m:
            portability[m.group(1).lower()] = {"total": int(m.group(2)), "OSSIE_SQL_2026": int(m.group(3)),
                                               "ANSI_SQL": int(m.group(4)), "other": int(m.group(5))}
    ext = re.search(r"nonportable_extensions: (none|(\d+) entr)", text)
    extensions = None if ext is None else 0 if ext.group(1) == "none" else int(ext.group(2))
    verdict = "PASSED" if passed and not failed and code == 0 else "FAILED"
    by_kind = collections.Counter(re.match(r"\[(\w+)\]", e).group(1) for e in errors)
    other = [ln for ln in lines if ln.startswith("Error:")]  # the validator itself could not read or check the file
    return {"verdict": verdict, "exit_code": code, "errors": int(failed.group(1)) if failed else len(errors) + len(other),
            "errors_by_kind": dict(by_kind), "error_lines": (errors + other)[:20], "warnings": len(warnings),
            "warning_lines": warnings[:20], "portability": portability, "nonportable_extensions": extensions}


_MF_SUMMARY = re.compile(r"\(ERRORS: (\d+), FUTURE_ERRORS: (\d+), WARNINGS: (\d+)\)")
_MF_ITEM = re.compile(r"^\s*•\s*(ERROR|FUTURE_ERROR|WARNING):\s*(.*)$")


def read_metricflow(code: int, text: str) -> dict:
    """``mf validate-configs`` output: the counts it prints, and its findings grouped by kind."""
    m = _MF_SUMMARY.search(_ANSI.sub("", text))
    by_kind: collections.Counter = collections.Counter()
    for ln in _clean(text):
        item = _MF_ITEM.match(ln)
        if item:
            by_kind[f"{item.group(1)}: {kind(item.group(2))}"] += 1
    if m is None:
        lines = [ln for ln in _clean(text) if re.search(r"(?i)error|exception|unable|not found", ln)]
        return {"ran": False, "exit_code": code, "errors": None, "future_errors": None, "warnings": None,
                "by_kind": dict(by_kind), "problem": " ".join(lines[:4])[:500] or f"exit code {code}, no summary line"}
    return {"ran": True, "exit_code": code, "errors": int(m.group(1)), "future_errors": int(m.group(2)),
            "warnings": int(m.group(3)), "by_kind": dict(by_kind.most_common())}


_DBT_PROBLEM = re.compile(r"(?i)\berror\b|invalid|failed|not set|exception|could not|unable|not found")


def read_dbt_parse(code: int, text: str) -> dict:
    """``dbt parse``: ok or not, and its error lines grouped by kind."""
    lines = [ln.strip() for ln in _clean(text) if _DBT_PROBLEM.search(ln) and "deprecat" not in ln.lower()]
    lines = [ln for ln in lines if ln not in ("Encountered an error:",)]
    return {"ok": code == 0, "exit_code": code, "by_kind": dict(collections.Counter(kind(ln) for ln in lines).most_common()),
            "error_lines": lines[:20]}


# ---------------------------------------------------------------- the three steps


def check_load(layer: Path) -> Step:
    try:
        model = load_model(layer)
    except Exception as exc:  # the library's own reason, whatever its type
        first = (str(exc).strip().splitlines() or [type(exc).__name__])[0]
        return Step("LOAD", FAIL, f"Ossie's library refuses it: {type(exc).__name__}: {first[:300]}",
                    details={"error": str(exc)[:2000]})
    datasets = model.datasets or []
    counts = {"datasets": len(datasets), "fields": sum(len(d.fields or []) for d in datasets),
              "metrics": sum(len(d.metrics or []) for d in datasets) + len(model.metrics or []),
              "relationships": len(model.relationships or [])}
    return Step("LOAD", PASS, "Ossie's library loads it: " + ", ".join(f"{v} {k}" for k, v in counts.items()),
                details=counts)


def check_validate(layer: Path, run: Run | None = None, ossie: Path | None = None) -> Step:
    run, ossie = run or run_command, ossie or OSSIE
    if not (ossie / VALIDATOR).exists():
        return Step("VALIDATE", NOT_RUN, f"Apache's validator is not at {ossie / VALIDATOR}; check out Ossie there")
    code, text = run(["uv", "run", "--no-project", VALIDATOR, "--report", str(Path(layer).resolve())], ossie, {})
    if _no_verdict(code):
        return Step("VALIDATE", NOT_RUN, f"Apache's validator gave no verdict: {text.strip()[:300]}",
                    details={"exit_code": code})
    v = read_validator(code, text)
    status = PASS if v["verdict"] == "PASSED" else FAIL
    summary = f"Apache's validator: {v['verdict']}; {v['errors']} errors, {v['warnings']} warnings"
    notes = []
    if v["errors_by_kind"]:
        notes.append("errors by kind: " + ", ".join(f"{k} {n}" for k, n in v["errors_by_kind"].items()))
    notes += v["error_lines"][:5]
    p = v["portability"]
    if p:
        parts = [f"{k} {c['total']} (OSSIE_SQL_2026 {c['OSSIE_SQL_2026']}, ANSI_SQL {c['ANSI_SQL']}, other {c['other']})"
                 for k, c in p.items()]
        ext = v["nonportable_extensions"]
        notes.append("portability: " + "; ".join(parts) + f"; nonportable_extensions {'?' if ext is None else ext}")
    return Step("VALIDATE", status, summary, notes, v)


def _profile(name: str, db: Path) -> str:
    return yaml.safe_dump({name: {"target": "dev", "outputs": {"dev": {"type": "duckdb", "path": str(db), "threads": 1}}}},
                          sort_keys=False)


def _project_config(project: Path) -> dict:
    path = project / "dbt_project.yml"
    try:
        return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.exists() else {}
    except yaml.YAMLError:
        return {}


def copy_project(project: Path, dest: Path) -> dict:
    """A working copy of a dbt project, without its build output or database files.

    A profile is written only when the project has none: DuckDB, under the project's profile name.
    """
    shutil.copytree(project, dest, ignore=shutil.ignore_patterns("target", "logs", "*.duckdb", "*.duckdb.wal"))
    wrote_profile = False
    if not (dest / "profiles.yml").exists():
        name = _project_config(dest).get("profile") or "default"
        (dest / "profiles.yml").write_text(_profile(str(name), dest / "layer_check.duckdb"), encoding="utf-8")
        wrote_profile = True
    return {"copied_from": str(project), "profile_written": wrote_profile}


def lake_sql(path: Path) -> str:
    """One file as a table, read as ``discover/lake.py`` reads it for its views."""
    from .discover.lake import reader_sql

    return f"select * from {reader_sql(path)}"


def lake_project(data_dir: Path, dest: Path) -> dict:
    """A minimal dbt project over a lake: one view model per file DuckDB can read as a table.

    The names come from ``discover/lake.py``'s ``open_lake``, which reads each file, so a file it
    leaves out is left out here too and the names stay the ones the layer's datasets carry.
    """
    from .discover.lake import open_lake

    if not Path(data_dir).is_dir():
        raise FileNotFoundError(f"no folder {data_dir}")
    con, views, skipped = open_lake(Path(data_dir).resolve())
    con.close()
    if not views:
        raise ValueError(f"no file in {data_dir} reads as a table")
    models = dest / "models"
    models.mkdir(parents=True, exist_ok=True)
    (dest / "dbt_project.yml").write_text(yaml.safe_dump(
        {"name": LAKE_PROJECT, "version": "1.0.0", "config-version": 2, "profile": LAKE_PROJECT,
         "model-paths": ["models"], "models": {LAKE_PROJECT: {"+materialized": "view"}}}, sort_keys=False), encoding="utf-8")
    (dest / "profiles.yml").write_text(_profile(LAKE_PROJECT, dest / "lake.duckdb"), encoding="utf-8")
    for name, path in views.items():
        (models / f"{name}.sql").write_text(lake_sql(path) + "\n", encoding="utf-8")
    return {"lake": str(data_dir), "models": len(views), "files_left_out": [str(p) for p in skipped]}


def _layer_dict(layer: Path) -> dict:
    doc = yaml.safe_load(Path(layer).read_text(encoding="utf-8")) or {}
    if isinstance(doc, dict) and "semantic_model" in doc:  # the wrapped form holds one model in a list
        doc = doc["semantic_model"][0]
    if not isinstance(doc, dict):
        raise ValueError("the file is not one semantic model")
    return doc


def _emit_into(layer: Path, project: Path) -> dict:
    doc = _layer_dict(layer)
    paths = _project_config(project).get("model-paths") or ["models"]
    out = project / paths[0] / EMIT_DIR
    result = emit(doc, project, row_counts=True)
    out.mkdir(parents=True, exist_ok=True)
    for name, text in result.files.items():
        (out / name).write_text(text, encoding="utf-8")
    report = result.report
    row_counts = sum(1 for k in report["kept"] if k["kind"] == "metric" and k["why"] == "a row count")
    skipped = collections.Counter(s["kind"] for s in report["skipped"])
    reasons = collections.Counter(f"{s['kind']}: {s['why']}" for s in report["skipped"])
    return {"datasets": len(doc.get("datasets") or []), "counts": report["counts"], "row_count_metrics": row_counts,
            "layer_metrics": report["counts"]["metrics"] - row_counts, "skipped": dict(skipped),
            "skipped_reasons": reasons.most_common(5), "renamed": len(report["renamed"])}


def check_convert(layer: Path, project: Path | None = None, lake: Path | None = None, run: Run | None = None) -> Step:
    """Emit the layer into a working dbt project, then ask dbt and MetricFlow whether they accept it."""
    run = run or run_command
    if project is None and lake is None:
        return Step("CONVERT", NOT_RUN, "no dbt project and no lake given (--project or --lake), so nothing "
                    "was converted; until it is, the layer is a draft")
    with tempfile.TemporaryDirectory(prefix="layer-check-") as tmp:
        dest = Path(tmp) / "project"
        details: dict = {}
        try:  # a project that cannot be read is our problem, not the layer's
            if project is not None:
                where = f"a copy of the dbt project {project}"
                details["project"] = copy_project(Path(project), dest)
            else:
                details["project"] = lake_project(Path(lake), dest)
                where = f"a dbt wrapper over the lake {lake} ({details['project']['models']} models)"
        except Exception as exc:
            return Step("CONVERT", NOT_RUN, f"no dbt project to convert into: {type(exc).__name__}: {str(exc)[:300]}",
                        details=details)
        try:
            details["emit"] = _emit_into(layer, dest)
        except Exception as exc:
            return Step("CONVERT", FAIL, f"the emitter could not write it: {type(exc).__name__}: {str(exc)[:300]}",
                        details=details)
        e = details["emit"]
        emitted = (f"emitted {e['counts']['semantic_models']} semantic models from {e['datasets']} datasets, "
                   f"{e['counts']['metrics']} metrics "
                   f"({e['layer_metrics']} from the layer, {e['row_count_metrics']} row counts added)")
        env = {"DBT_PROFILES_DIR": str(dest), "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}
        notes = [f"into {where}, file {EMIT_DIR}/{SEMANTIC_FILE}"]
        if e["skipped"]:
            notes.append("the emitter skipped: " + ", ".join(f"{k} {n}" for k, n in e["skipped"].items()))
            notes += [f"  {n} x {why[:200]}" for why, n in e["skipped_reasons"][:3]]
        code, text = run([*DBT_TOOLS, "dbt", "parse", "--no-partial-parse"], dest, env)
        if _no_verdict(code):
            return Step("CONVERT", NOT_RUN, f"{emitted}; dbt parse gave no verdict: {text.strip()[:300]}", notes, details)
        details["parse"] = read_dbt_parse(code, text)
        if not details["parse"]["ok"]:
            notes += [f"dbt: {n} x {k}" for k, n in list(details["parse"]["by_kind"].items())[:6]]
            return Step("CONVERT", FAIL, f"{emitted}; dbt parse FAILED; MetricFlow not run", notes, details)
        code, text = run([*DBT_TOOLS, "mf", "validate-configs", "--skip-dw", "--show-all"], dest, env)
        if _no_verdict(code):
            return Step("CONVERT", NOT_RUN, f"{emitted}; dbt parse ok; mf validate-configs gave no verdict: "
                        f"{text.strip()[:300]}", notes, details)
        mf = read_metricflow(code, text)
        details["metricflow"] = mf
        notes += [f"MetricFlow {k} ({n})" for k, n in list(mf["by_kind"].items())[:8]]
        if not mf["ran"]:
            notes.append(f"MetricFlow: {mf['problem']}")
            return Step("CONVERT", FAIL, f"{emitted}; dbt parse ok; mf validate-configs did not finish", notes, details)
        accepted = mf["errors"] == 0 and mf["exit_code"] == 0
        if mf["errors"] == 0 and mf["exit_code"] != 0:
            notes.append(f"MetricFlow counted no error but exited with code {mf['exit_code']}")
        counts = f"{mf['errors']} errors, {mf['future_errors']} future errors, {mf['warnings']} warnings"
        return Step("CONVERT", PASS if accepted else FAIL,
                    f"{emitted}; dbt parse ok; mf validate-configs --skip-dw: {counts}", notes, details)


def check_layer(layer: Path, project: Path | None = None, lake: Path | None = None, run: Run | None = None,
                ossie: Path | None = None) -> Check:
    """All three steps of rule 23. Each runs whatever the others found, so a draft shows every reason."""
    layer = Path(layer)
    target = f"dbt project {project}" if project else f"lake {lake}" if lake else "none"
    steps = [check_load(layer), check_validate(layer, run, ossie), check_convert(layer, project, lake, run)]
    return Check(str(layer), target, steps)


def render(check: Check) -> str:
    out = [f"layer   {check.layer}", f"target  {check.target}", ""]
    for i, s in enumerate(check.steps, 1):
        out.append(f"  {i} {s.name:<9} {s.status:<8} {s.summary}")
        out += [f"{'':<23}{note}" for note in s.notes]
    open_steps = [f"{i} {s.name} {s.status.lower()}" for i, s in enumerate(check.steps, 1) if s.status != PASS]
    out.append("")
    if open_steps:
        out.append(f"verdict: draft (rule 23): {', '.join(open_steps)}")
    else:
        out.append("verdict: semantic layer (rule 23): it loads, validates and converts")
    return "\n".join(out)
