"""Discover with agents: proposers add meaning to the structure code found; a critic tries to refute it.

Alpha A17, the agent stages of the loop in DESIGN.md section 21 (stages 4 to 7). It is built
once per project, from the project's database and its dbt files as shipped: never from a
task's statement, setup, solution or tests.

    1. code        the structure, from the database (``discover_layer``)
    2. code        the meaning the project already declares: descriptions and key tests from
                   its YAML files, and which models each model reads. This is the documented
                   layer, kept as a control.
    3. proposers   one agent for each slice of datasets, with skill files. They add descriptions,
                   notes and metrics. A note needs a query that runs and returns rows; every part
                   passes the layer's checks before it enters (``LayerEditor``)
    4. critic      an agent that wrote nothing, and may refute a part only with a query that
                   returns rows showing the problem
    5. code        the parts that survive are applied again to the documented layer, and the
                   result is validated as Ossie
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from langchain_core.tools import StructuredTool, ToolException
from pydantic import BaseModel, Field

from ...brain.semantic import load_model, outline
from ..bridge.tools import describe as describe_parts
from ..connect import ReadOnlyDuckDB
from ..kit.agent import build_agent, run_agent
from ..kit.meter import Limits, Meter
from ..kit.middleware import _model_name
from ..kit.tools import make_sql_tool
from ..learn.improver import LayerEditor
from ..trace import TraceRecorder
from .estate import discover_layer

HERE = Path(__file__).parent
SKILLS = HERE / "skills"
PROPOSER_PROMPT = HERE / "builder_proposer.md"
CRITIC_PROMPT = HERE / "builder_critic.md"
SKIP_DIRS = {"dbt_packages", "target", "logs", ".git", "__pycache__"}
SLICE = 25  # datasets an agent works on at once
MAX_FILE = 6000  # characters of a file shown at once, the same window as the shell tool


# ----------------------------------------------------------------------------------------
# What the project declares, read by code
# ----------------------------------------------------------------------------------------
@dataclass
class ProjectFacts:
    root: Path
    declared: dict[str, dict] = field(default_factory=dict)  # model or source table, lower case -> description, columns
    reads: dict[str, set[str]] = field(default_factory=dict)  # model -> the models and source tables it reads
    folder: dict[str, str] = field(default_factory=dict)  # model -> the folder of its SQL file
    sources: dict[str, tuple[str, str]] = field(default_factory=dict)  # table, lower case -> (source name, table name)
    files: list[str] = field(default_factory=list)  # paths an agent may read, relative to root


def _items(x) -> list:
    if isinstance(x, list):
        return x
    if isinstance(x, dict):
        return [x]
    return []


def _test_names(column: dict) -> set[str]:
    names = set()
    for t in _items(column.get("tests")) + _items(column.get("data_tests")):
        if isinstance(t, str):
            names.add(t)
        elif isinstance(t, dict) and t:
            names.add(next(iter(t)))
    return names


def project_facts(root: Path | str) -> ProjectFacts:
    """Descriptions, key tests and lineage from a dbt project's own files. No model is called."""
    root = Path(root)
    facts = ProjectFacts(root)
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or SKIP_DIRS & set(rel.parts):
            continue
        facts.files.append(str(rel))
        if path.suffix in (".yml", ".yaml"):
            try:
                doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            except Exception:
                continue
            if not isinstance(doc, dict):
                continue
            tables = []
            for src in _items(doc.get("sources")):
                if isinstance(src, dict):
                    for t in _items(src.get("tables")):
                        if isinstance(t, dict) and t.get("name"):
                            tables.append(t)
                            table = str(t.get("identifier") or t["name"]).lower()
                            facts.sources[table] = (str(src.get("name")), str(t["name"]))
            for item in _items(doc.get("models")) + tables:
                if not isinstance(item, dict) or not item.get("name"):
                    continue
                entry = facts.declared.setdefault(str(item["name"]).lower(), {"description": "", "columns": {}})
                entry["description"] = entry["description"] or str(item.get("description") or "").strip()
                for column in _items(item.get("columns")):
                    if isinstance(column, dict) and column.get("name"):
                        entry["columns"][str(column["name"]).lower()] = {
                            "description": str(column.get("description") or "").strip(), "tests": _test_names(column)}
        elif path.suffix == ".sql" and "models" in rel.parts:
            text = path.read_text(encoding="utf-8", errors="replace")
            name = path.stem.lower()
            refs = {r.lower() for r in re.findall(r"ref\(\s*['\"]([^'\"]+)['\"]\s*\)", text)}
            refs |= {t.lower() for t in re.findall(r"source\(\s*['\"][^'\"]+['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*\)", text)}
            facts.reads[name] = refs
            facts.folder[name] = str(rel.parent)
    return facts


def documented_layer(run_query, name: str, facts: ProjectFacts) -> dict:
    """The structure from the database, with the meaning the project declares folded in."""
    doc = discover_layer(run_query, name)
    for d in doc["datasets"]:
        table = str(d["source"]).rsplit(".", 1)[-1].lower()
        declared = facts.declared.get(table)
        if table in facts.reads:
            reads = sorted(facts.reads[table])
            d["description"] += (f" A dbt model in {facts.folder[table]}" + (f", reading {', '.join(reads)}" if reads else "")
                                 + f". In dbt SQL write {{{{ ref('{table}') }}}}.")
        elif table in facts.sources:  # dbt SQL names a source through source(), never by its table
            s_name, t_name = facts.sources[table]
            d["description"] += f" A dbt source. In dbt SQL write {{{{ source('{s_name}', '{t_name}') }}}}, not the table's name."
        if not declared:
            continue
        if declared["description"]:
            d["description"] = f"{declared['description']} {d['description']}"
        columns = declared["columns"]
        for f in d["fields"]:
            found = columns.get(f["name"].lower())
            if found and found["description"]:
                f["description"] = found["description"]
        if not d.get("primary_key"):  # a key the project tests for, where profiling chose none
            tested = [f["name"] for f in d["fields"] if {"unique", "not_null"} <= columns.get(f["name"].lower(), {}).get("tests", set())]
            if len(tested) == 1:
                d["primary_key"] = tested
    for d in doc["datasets"]:  # Ossie's time dimension: every date or timestamp field is one; no judgement needed
        for f in d["fields"]:
            if f.get("datatype") in ("Date", "DateTime", "DateTimeTz", "Time"):
                f["dimension"] = {"is_time": True}
    doc["description"] = doc["description"].replace("Discovered from the database alone, with no model",
                                                    "Discovered from the database and the project's own files, with no model")
    return doc


def hard_cases(doc: dict, facts: ProjectFacts, names: list[str]) -> list[str]:
    """What code could not decide in a slice, for the agents to resolve with evidence.

    Each kind was found on ADE-bench: tables with no key, keys that may be unique only because
    the table is small, empty tables, key names that several datasets share, joins that hold
    only in part, and tables the project declares but the database lacks.
    """
    sets = {d["name"]: d for d in doc["datasets"]}
    out = []
    for name in names:
        d = sets[name]
        rows = re.search(r"([\d,]+) rows", d.get("description", ""))
        n = int(rows.group(1).replace(",", "")) if rows else None
        if n == 0:
            out.append(f"{name}: empty. Say whether it is built by the project and why it has no rows.")
        elif not d.get("primary_key"):
            out.append(f"{name}: no key chosen. Find its grain; a key of several columns is allowed.")
        elif n is not None and n < 50:
            out.append(f"{name}: key {d['primary_key']} on only {n} rows. Check it is the grain, not chance.")
    shared = defaultdict(list)
    for d in doc["datasets"]:
        if d["name"] in names:
            for k in d.get("primary_key") or []:
                shared[k.lower()].append(d["name"])
    for k, owners in shared.items():
        if len(owners) > 1:
            out.append(f"key name {k} is the key of {', '.join(owners)}: say which is the entity and which are copies.")
    for r in doc.get("relationships", []):
        if (r["from"] in names or r["to"] in names) and r.get("ai_context"):
            out.append(f"join {r['from']} -> {r['to']} holds only in part: explain the rows without a match.")
    declared = set(facts.declared) - {str(d["source"]).rsplit(".", 1)[-1].lower() for d in doc["datasets"]}
    if declared and names and names == sorted(sets)[:len(names)]:
        out.append("declared in the project's files but not in the database: " + ", ".join(sorted(declared)[:20]))
    return out[:40]


# ----------------------------------------------------------------------------------------
# The parts agents add, and what checks them
# ----------------------------------------------------------------------------------------
@dataclass
class Part:
    id: int
    kind: str  # describe, note or metric
    target: str
    text: str
    sql: str = ""  # a note's evidence, or a metric's expression
    by: str = ""
    refuted: str = ""  # the critic's reason, with its query


class Builder:
    """Holds the layer being built, the parts admitted so far, and the tools that change them."""

    def __init__(self, layer_path: Path, db_path: Path):
        self.db_path = Path(db_path)
        self.editor = LayerEditor(Path(layer_path), self.open_query)
        self.parts: list[Part] = []
        self._query_fn = None  # the read-only query function the agents' sql tool uses, set by build()

    @contextmanager
    def open_query(self):
        with ReadOnlyDuckDB(self.db_path) as run:
            yield run

    def model(self):
        return self.editor.model()

    def _evidence(self, sql: str) -> int:
        if not re.match(r"\s*(select|with)\b", sql or "", re.I):
            raise ToolException("refused: evidence is one SELECT or WITH query")
        with self.open_query() as run:
            try:
                rows = run(sql)
            except Exception as exc:
                raise ToolException(f"refused: the evidence query failed: {type(exc).__name__}: {str(exc)[:200]}") from None
        if not rows:
            raise ToolException("refused: the evidence query returned no rows")
        return len(rows)

    def describe(self, target: str, text: str, by: str) -> str:
        text = text.strip()
        if not 10 <= len(text) <= 400:
            raise ToolException("refused: a description is 10 to 400 characters")
        import copy

        doc = copy.deepcopy(self.editor.doc)
        node = self.editor._find(doc, target)
        before = (node.get("description") or "").strip()
        node["description"] = f"{text} {before}".strip() if before and not before.startswith(text) else text
        result = self.editor._admit(doc, "describe", target, f"description of {target}: {text[:120]}")
        self.parts.append(Part(len(self.parts), "describe", target, text, by=by))
        return result

    def note(self, target: str, text: str, evidence_sql: str, by: str) -> str:
        rows = self._evidence(evidence_sql)
        result = self.editor.note(target, text)
        self.parts.append(Part(len(self.parts), "note", target, text.strip(), evidence_sql.strip(), by=by))
        return f"{result} (evidence: {rows} rows)"

    def metric(self, dataset: str, name: str, sql: str, description: str, by: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9_]{1,60}", name):
            raise ToolException("refused: a metric name is lower case letters, digits and underscores")
        result = self.editor.metric(dataset, name, sql, description)
        self.parts.append(Part(len(self.parts), "metric", f"{dataset}.{name}", description.strip(), sql.strip(), by=by))
        return result

    def key(self, dataset: str, columns: list[str], by: str) -> str:
        """Set a dataset's key, one column or several. The layer's check tests that it is unique and present."""
        import copy

        doc = copy.deepcopy(self.editor.doc)
        node = self.editor._find(doc, dataset)
        names = {f["name"] for f in node.get("fields", [])}
        if not columns or any(c not in names for c in columns):
            raise ToolException(f"refused: every key column must be a field of {dataset}")
        node["primary_key"] = list(columns)
        result = self.editor._admit(doc, "key", dataset, f"key of {dataset}: {', '.join(columns)}")
        self.parts.append(Part(len(self.parts), "key", dataset, ", ".join(columns), by=by))
        return result

    def join(self, from_dataset: str, from_columns: list[str], to_dataset: str, to_columns: list[str], by: str) -> str:
        """Add a many-to-one join. The layer's check tests that every row finds its match."""
        import copy

        doc = copy.deepcopy(self.editor.doc)
        child, parent = self.editor._find(doc, from_dataset), self.editor._find(doc, to_dataset)
        if not from_columns or len(from_columns) != len(to_columns):
            raise ToolException("refused: give the same number of columns on each side")
        if any(c not in {f["name"] for f in child.get("fields", [])} for c in from_columns) or \
                any(c not in {f["name"] for f in parent.get("fields", [])} for c in to_columns):
            raise ToolException("refused: every join column must be a field of its dataset")
        name = f"{from_dataset}__{'_'.join(from_columns)}__{to_dataset}".lower()[:120]
        if any(r["name"] == name for r in doc.get("relationships", [])):
            raise ToolException("refused: that join is in the layer already")
        doc.setdefault("relationships", []).append({"name": name, "from": from_dataset, "to": to_dataset,
                                                    "from_columns": list(from_columns), "to_columns": list(to_columns),
                                                    "cardinality": "ManyToOne"})
        result = self.editor._admit(doc, "join", name, f"join {from_dataset}({', '.join(from_columns)}) -> {to_dataset}")
        self.parts.append(Part(len(self.parts), "join", name, f"{from_dataset}|{','.join(from_columns)}|{to_dataset}|{','.join(to_columns)}", by=by))
        return result

    def field(self, target: str, description: str = "", default_aggregation: str = "", synonyms: list[str] | None = None,
              by: str = "") -> str:
        """Ossie's field metadata: a description, an aggregation hint (extended_metadata), synonyms (ai_context)."""
        import copy

        if "." not in target:
            raise ToolException("refused: give dataset.field")
        doc = copy.deepcopy(self.editor.doc)
        node = self.editor._find(doc, target)
        if description:
            node["description"] = description.strip()
        if default_aggregation:
            node.setdefault("extended_metadata", {})["default_aggregation"] = default_aggregation
        if synonyms:
            context = node.get("ai_context") if isinstance(node.get("ai_context"), dict) else {}
            context["synonyms"] = sorted(set((context.get("synonyms") or []) + [str(x) for x in synonyms]))
            node["ai_context"] = context
        result = self.editor._admit(doc, "field", target, f"metadata of {target}")
        text = "|".join([description.strip(), default_aggregation, ",".join(synonyms or [])])
        self.parts.append(Part(len(self.parts), "field", target, text, by=by))
        return result

    def unique_key(self, dataset: str, columns: list[str], by: str = "") -> str:
        """An alternate key; the layer's check tests that it is unique and present."""
        import copy

        doc = copy.deepcopy(self.editor.doc)
        node = self.editor._find(doc, dataset)
        if not columns or any(c not in {f["name"] for f in node.get("fields", [])} for c in columns):
            raise ToolException(f"refused: every key column must be a field of {dataset}")
        node.setdefault("unique_keys", []).append(list(columns))
        result = self.editor._admit(doc, "unique_key", dataset, f"unique key of {dataset}: {', '.join(columns)}")
        self.parts.append(Part(len(self.parts), "unique_key", dataset, ", ".join(columns), by=by))
        return result

    def validate(self) -> str:
        """Ossie's own validator on the layer as it stands: verdict, warnings, portability."""
        import subprocess
        import tempfile

        validator = Path(__file__).resolve().parents[4] / "external" / "ossie" / "validation" / "validate.py"
        if not validator.exists():
            return "the Ossie validator is not checked out (external/ossie); the layer's own checks still apply"
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            yaml.safe_dump(self.editor.doc, f, sort_keys=False, allow_unicode=True)
        out = subprocess.run(["uv", "run", "--no-project", str(validator), "--report", f.name], capture_output=True,
                             text=True, cwd=validator.parents[1], timeout=120)
        lines = [ln for ln in (out.stdout + out.stderr).splitlines() if ln.strip() and "Installed" not in ln]
        return "\n".join(lines[:40])

    def compile(self, metrics: list[str], dimensions: list[str], limit: int = 10) -> str:
        """Names to SQL through the layer's joins, run on the data: a metric and its joins tested end to end."""
        from ...brain.compile import CompileError, compile_query

        try:
            plan = compile_query(self.model(), metrics, dimensions, (), (), limit)
        except CompileError as exc:
            raise ToolException(f"refused: {exc}") from None
        with self.open_query() as run:
            try:
                rows = run(plan.sql)
            except Exception as exc:
                raise ToolException(f"the SQL failed: {type(exc).__name__}: {str(exc)[:300]}") from None
        shown = "\n".join(" | ".join(str(v) for v in r) for r in rows[:limit])
        return f"SQL:\n{plan.sql}\n\nrows ({len(rows)}):\n{shown}"

    def refute(self, part_id: int, reason: str, sql: str) -> str:
        part = next((p for p in self.parts if p.id == part_id), None)
        if part is None:
            raise ToolException(f"refused: no part {part_id}")
        rows = self._evidence(sql)
        part.refuted = f"{reason.strip()[:300]} (query: {sql.strip()[:300]}; {rows} rows)"
        return f"part {part_id} refuted"


def assemble(documented: Path, db_path: Path, parts: list[Part]) -> tuple[LayerEditor, list[Part]]:
    """The documented layer with every part that was not refuted, each one checked again."""
    builder = Builder(documented, db_path)
    kept = []
    for p in parts:
        if p.refuted:
            continue
        try:
            if p.kind == "field":
                desc, agg, syn = (p.text.split("|") + ["", ""])[:3]
                builder.field(p.target, desc, agg, [x for x in syn.split(",") if x], p.by)
            elif p.kind == "unique_key":
                builder.unique_key(p.target, [c.strip() for c in p.text.split(",")], p.by)
            elif p.kind == "key":
                builder.key(p.target, [c.strip() for c in p.text.split(",")], p.by)
            elif p.kind == "join":
                fd, fc, td, tc = p.text.split("|")
                builder.join(fd, fc.split(","), td, tc.split(","), p.by)
            elif p.kind == "describe":
                builder.describe(p.target, p.text, p.by)
            elif p.kind == "note":
                builder.note(p.target, p.text, p.sql, p.by)
            else:
                dataset, name = p.target.rsplit(".", 1)
                builder.metric(dataset, name, p.sql, p.text, p.by)
            kept.append(p)
        except ToolException:
            continue
    return builder.editor, kept


# ----------------------------------------------------------------------------------------
# Tools
# ----------------------------------------------------------------------------------------
class _Target(BaseModel):
    target: str = Field(description="A dataset name, or dataset.field")
    text: str = Field(description="The text")


class _Note(BaseModel):
    target: str = Field(description="A dataset name, or dataset.field, or 'model' for the whole project")
    text: str = Field(description="One rule an analytics engineer needs, in general terms; at most 700 characters")
    evidence_sql: str = Field(description="One SELECT over the database whose rows show the rule holds")


class _Metric(BaseModel):
    dataset: str = Field(description="The dataset the metric belongs to")
    name: str = Field(description="lower_case_name")
    sql: str = Field(description="One aggregate expression over the dataset's columns, such as count(distinct driver_id)")
    description: str = Field(description="What it counts, and over which rows")


class _Refute(BaseModel):
    part_id: int = Field(description="The id of the part, from `parts`")
    reason: str = Field(description="What is wrong with it")
    sql: str = Field(description="One SELECT whose rows show the problem")


def _reader_tools(builder: Builder, facts: ProjectFacts) -> list:
    def files() -> str:
        """List the project's files: models, schema files, macros, seeds."""
        return "\n".join(facts.files)

    def read(path: str) -> str:
        """Read one of the project's files, by the path `files` gives."""
        if path not in facts.files:
            raise ToolException("refused: not a project file; use `files`")
        text = (facts.root / path).read_text(encoding="utf-8", errors="replace")
        return text if len(text) <= MAX_FILE else text[:MAX_FILE] + f"\n... [{len(text) - MAX_FILE} more characters]"

    def skill(name: str = "") -> str:
        """A method file. Call with no name to list them."""
        names = sorted(p.stem for p in SKILLS.glob("*.md"))
        if name not in names:
            return "skills: " + ", ".join(names)
        return (SKILLS / f"{name}.md").read_text(encoding="utf-8")

    def layer(names: str = "") -> str:
        """The layer as it stands: give dataset or dataset.field names, comma separated, for their full entry."""
        model = builder.model()
        if not names.strip():
            return outline(model, fields=False)
        return describe_parts(model, [n for n in names.split(",") if n.strip()])[0]

    return [StructuredTool.from_function(f, handle_tool_error=True) for f in (files, read, skill, layer)] + [
        make_sql_tool(builder._query_fn)]


def _python_tool(sandbox) -> list:
    if sandbox is None:
        return []

    def python(code: str, name: str = "") -> str:
        """Run a Python program in a sandbox: duckdb is installed; the database is /data/db.duckdb (open it
        read-only); the dbt project is in /project; /work keeps your files between runs; no network. Give a
        name to keep a program and run it again. Output over 8,000 characters is cut in the middle."""
        return sandbox(code, name)

    return [StructuredTool.from_function(python, handle_tool_error=True)]


def proposer_tools(builder: Builder, facts: ProjectFacts, who: str, sandbox=None) -> list:
    def describe(target: str, text: str) -> str:
        """Add a description to a dataset or a field: what it holds and at what grain."""
        return builder.describe(target, text, who)

    def note(target: str, text: str, evidence_sql: str) -> str:
        """Add a rule to a dataset, a field or the model. Its evidence query must run and return rows."""
        return builder.note(target, text, evidence_sql, who)

    def metric(dataset: str, name: str, sql: str, description: str) -> str:
        """Add a metric the project computes. It must compile and run on the data."""
        return builder.metric(dataset, name, sql, description, who)

    def key(dataset: str, columns: list[str]) -> str:
        """Set a dataset's key: one column or several. It must be unique and never null in the data."""
        return builder.key(dataset, columns, who)

    def join(from_dataset: str, from_columns: list[str], to_dataset: str, to_columns: list[str]) -> str:
        """Add a many-to-one join. Every row of from_dataset must find a row of to_dataset; for a join that
        holds only in part, write a note instead."""
        return builder.join(from_dataset, from_columns, to_dataset, to_columns, who)

    def field(target: str, description: str = "", default_aggregation: str = "", synonyms: list[str] | None = None) -> str:
        """Set a field's metadata (target is dataset.field): a description; an aggregation hint, one of sum, avg, min,
        max, count, count_distinct, median, none (none for running totals and levels that must not be summed);
        synonyms people use for it."""
        return builder.field(target, description, default_aggregation, synonyms, who)

    def unique_key(dataset: str, columns: list[str]) -> str:
        """Declare an alternate key of a dataset, so that joins to it are keyed. It must be unique and present."""
        return builder.unique_key(dataset, columns, who)

    def validate() -> str:
        """Run Apache Ossie's own validator on the layer as it stands; read its warnings and fix them."""
        return builder.validate()

    def compile(metrics: list[str], dimensions: list[str]) -> str:
        """Compile metric and dimension names to SQL through the layer's joins and run it, to see its numbers."""
        return builder.compile(metrics, dimensions)

    return _reader_tools(builder, facts) + _python_tool(sandbox) + [
        StructuredTool.from_function(field, handle_tool_error=True),
        StructuredTool.from_function(unique_key, handle_tool_error=True),
        StructuredTool.from_function(validate, handle_tool_error=True),
        StructuredTool.from_function(compile, handle_tool_error=True),
        StructuredTool.from_function(describe, args_schema=_Target, handle_tool_error=True),
        StructuredTool.from_function(note, args_schema=_Note, handle_tool_error=True),
        StructuredTool.from_function(metric, args_schema=_Metric, handle_tool_error=True),
        StructuredTool.from_function(key, handle_tool_error=True),
        StructuredTool.from_function(join, handle_tool_error=True)]


def critic_tools(builder: Builder, facts: ProjectFacts, sandbox=None) -> list:
    def parts() -> str:
        """Every part the proposers added, with its id, its evidence and who wrote it."""
        return "\n".join(f"[{p.id}] {p.kind} on {p.target}: {p.text[:300]}" + (f"\n     evidence or sql: {p.sql[:300]}" if p.sql else "")
                         + (f"\n     REFUTED: {p.refuted}" if p.refuted else "") for p in builder.parts) or "no parts"

    def refute(part_id: int, reason: str, sql: str) -> str:
        """Refute a part with a query whose rows show it is wrong. A part you cannot show wrong stays."""
        return builder.refute(part_id, reason, sql)

    return _reader_tools(builder, facts) + _python_tool(sandbox) + [StructuredTool.from_function(parts, handle_tool_error=True),
                                            StructuredTool.from_function(refute, args_schema=_Refute, handle_tool_error=True)]


# ----------------------------------------------------------------------------------------
# The whole build
# ----------------------------------------------------------------------------------------
def slices(doc: dict, facts: ProjectFacts, size: int = SLICE) -> list[list[str]]:
    """Datasets grouped by the folder of their dbt model, sources first, in slices of at most ``size``."""
    groups: dict[str, list[str]] = defaultdict(list)
    for d in doc["datasets"]:
        table = str(d["source"]).rsplit(".", 1)[-1].lower()
        groups[facts.folder.get(table, "sources and other tables")].append(d["name"])
    out: list[list[str]] = []
    for _, names in sorted(groups.items()):  # folders packed together up to the size; a large folder is split
        for i in range(0, len(names), size):
            part = names[i:i + size]
            if out and len(out[-1]) + len(part) <= size:
                out[-1] += part
            else:
                out.append(part)
    return out


def build(project_root: Path, db_path: Path, out_dir: Path, model, price_in: float | None = None,
          price_out: float | None = None, proposer_limits: Limits | None = None, critic_limits: Limits | None = None,
          trace_dir: Path | None = None, programs: bool = False, name: str | None = None,
          slice_size: int = SLICE, agent_usd: float | None = None) -> dict:
    """Build one project's layer. Writes documented.yaml, then semantic_model.yaml and build.json in ``out_dir``;
    with ``programs``, the agents also have a Python sandbox, and the layer is programmatic.yaml with
    build-programmatic.json. The two builds differ in that one tool and its skill file."""
    final_name, record_name = ("programmatic.yaml", "build-programmatic.json") if programs else ("semantic_model.yaml", "build.json")
    if name:  # a named build, such as one by a larger model, keeps its own files
        final_name, record_name = f"{name}.yaml", f"build-{name}.json"
    out_dir.mkdir(parents=True, exist_ok=True)
    trace_dir = trace_dir or out_dir
    trace_dir.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"\W+", "_", db_path.stem).strip("_").lower()
    facts = project_facts(project_root)
    with ReadOnlyDuckDB(db_path) as run:
        documented = documented_layer(run, name, facts)
    documented_path = out_dir / "documented.yaml"
    documented_path.write_text(yaml.safe_dump(documented, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
    load_model(documented_path)

    builder = Builder(documented_path, db_path)
    sandbox = None
    if programs:
        from .sandbox import PythonSandbox, ensure_image

        ensure_image()
        sandbox = PythonSandbox(db_path, project_root, trace_dir / "work")
    with ReadOnlyDuckDB(db_path) as run:
        builder._query_fn = run
        spent = {"usd": 0.0, "model_calls": 0}
        agents = []
        for k, names in enumerate(slices(documented, facts, slice_size)):
            who = f"proposer-{k}"
            limits = proposer_limits or Limits(model_calls=24, tool_calls=50, seconds=600.0, usd=agent_usd or 0.12)
            meter = Meter(limits, price_in, price_out)
            with TraceRecorder(trace_dir / f"{who}.trace.jsonl") as trace:
                graph, mw = build_agent(model, proposer_tools(builder, facts, who, sandbox),
                                        PROPOSER_PROMPT.read_text(encoding="utf-8"), meter, trace)
                trace.step("node", who, event="start", model=_model_name(model), datasets=names)
                cases = hard_cases(builder.editor.doc, facts, names)
                run_agent(graph, f"Your slice of the project's datasets:\n{', '.join(names)}\n\n"
                                 + ("What code could not decide here, to resolve first:\n- " + "\n- ".join(cases) + "\n\n" if cases else "")
                                 + f"The layer so far, for the whole project:\n{outline(builder.model(), fields=False)[:5000]}", limits)
                trace.step("node", who, event="end", stopped=mw.stopped, parts=sum(p.by == who for p in builder.parts))
            spent["usd"] += meter.usd
            spent["model_calls"] += meter.model_calls
            agents.append({"who": who, "datasets": len(names), "parts": sum(p.by == who for p in builder.parts),
                           "usd": round(meter.usd, 4), "stopped": mw.stopped})
        limits = critic_limits or Limits(model_calls=24, tool_calls=50, seconds=600.0, usd=agent_usd or 0.12)
        meter = Meter(limits, price_in, price_out)
        with TraceRecorder(trace_dir / "critic.trace.jsonl") as trace:
            graph, mw = build_agent(model, critic_tools(builder, facts, sandbox), CRITIC_PROMPT.read_text(encoding="utf-8"), meter, trace)
            trace.step("node", "critic", event="start", model=_model_name(model))
            run_agent(graph, f"The proposers added {len(builder.parts)} parts. Start with `parts`.", limits)
            trace.step("node", "critic", event="end", stopped=mw.stopped, refuted=sum(bool(p.refuted) for p in builder.parts))
        spent["usd"] += meter.usd
        spent["model_calls"] += meter.model_calls
        agents.append({"who": "critic", "refuted": sum(bool(p.refuted) for p in builder.parts), "usd": round(meter.usd, 4),
                       "stopped": mw.stopped})

    editor, kept = assemble(documented_path, db_path, builder.parts)
    final = editor.save(out_dir / final_name,
                        f"# Built by agents for {name}: {len(kept)} parts kept of {len(builder.parts)} proposed; "
                        f"{sum(bool(p.refuted) for p in builder.parts)} refuted by the critic. Alpha A17.")
    load_model(final)
    record = {"project": name, "documented": str(documented_path), "built": str(final),
              "datasets": len(documented["datasets"]), "parts": [p.__dict__ for p in builder.parts],
              "kept": len(kept), "refuted": sum(bool(p.refuted) for p in builder.parts), "agents": agents,
              "usd": round(spent["usd"], 4), "model_calls": spent["model_calls"]}
    record["programs"] = programs
    (out_dir / record_name).write_text(json.dumps(record, indent=2, default=str) + "\n", encoding="utf-8")
    return record


# ----------------------------------------------------------------------------------------
# A one-time layer, filtered to one task's estate
# ----------------------------------------------------------------------------------------
def filter_to(doc: dict, tables: set[str]) -> tuple[dict, list[str]]:
    """The layer limited to the tables an estate holds now, and the dataset names dropped.

    A dataset whose table is absent is dropped, with every join that touches it, and every
    sentence of a description or note that names it. Built once from the whole estate, a layer is
    filtered this way at a task's setup, so that it holds nothing the task's own estate lacks:
    not a model the ticket asks the agent to create.
    """
    import copy

    doc = copy.deepcopy(doc)
    tables = {t.lower() for t in tables}
    keep, dropped = [], []
    for d in doc.get("datasets", []):
        table = str(d["source"]).rsplit(".", 1)[-1].lower()
        (keep if table in tables else dropped).append(d)
    names = {d["name"].lower() for d in dropped} | {str(d["source"]).rsplit(".", 1)[-1].lower() for d in dropped}
    gone = re.compile(r"(?<![a-z0-9_])(" + "|".join(map(re.escape, sorted(names, key=len, reverse=True))) + r")(?![a-z0-9_])", re.I) if names else None

    def clean(text: str) -> str:
        if not gone or not text:
            return text
        sentences = re.split(r"(?<=[.;])\s+", text)
        return " ".join(x for x in sentences if not gone.search(x)).strip()

    def clean_node(node: dict) -> None:
        if node.get("description"):
            node["description"] = clean(node["description"]) or node["description"].split(".")[0] + "."
            if gone and gone.search(node["description"]):
                node["description"] = ""
            if not node["description"]:
                node.pop("description")
        context = node.get("ai_context")
        if isinstance(context, dict) and context.get("instructions"):
            context["instructions"] = clean(context["instructions"])
            if not context["instructions"]:
                context.pop("instructions")
            if not context:
                node.pop("ai_context")

    doc["datasets"] = keep
    kept_names = {d["name"] for d in keep}
    doc["relationships"] = [r for r in doc.get("relationships", []) if r["from"] in kept_names and r["to"] in kept_names]
    if not doc["relationships"]:
        doc.pop("relationships")
    if doc.get("metrics") and gone:
        doc["metrics"] = [m for m in doc["metrics"] if not gone.search(str(m.get("expression")))]
    clean_node(doc)
    for d in keep:
        clean_node(d)
        for f in d.get("fields", []) + d.get("metrics", []):
            clean_node(f)
    return doc, sorted(d["name"] for d in dropped)
