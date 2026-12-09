"""Our agents, run by Harbor on Harbor tasks.

Harbor builds a task's container, hands the instruction to an agent, and then runs the
task's hidden test. The classes here are those agents. Each loop runs outside the container
and acts inside it. An agent never sees a task's ``tests/`` or ``solution/`` folder; Harbor
does not give an agent those.

    BrainInquire    answers one DABstep question. The database is built in the container
                    from the task's own files, every query runs there, and the answer is
                    written to /app/answer.txt for the verifier.
    BrainEngineer   does one build task through a shell in the container. What it leaves in
                    /app is what the verifier runs. With ``layer=discover`` the layer is found at
                    setup from the container's own database, with no model (``discover_layer``).
    BrainBuilder    builds one task's layer in that task's container after setup (alpha A17).
    ReplayAnswers   writes an answer that was already given, so that Harbor judges it.

Run from this project, with Harbor present:

    uv run --with harbor harbor run -p external/harbor/dabstep -i dabstep-5 \\
        -a brainharness.harness.harbor_agent:BrainInquire -m gpt-6-luna --ak layer=read

Harbor is imported only here, so the rest of the harness works without it.
"""

from __future__ import annotations

import asyncio
import base64
import json
import re
from pathlib import Path

from harbor.agents.base import BaseAgent
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from .. import __version__
from ..brain.semantic import load_model
from ..config import ROOT, load_env
from ..models import make_model, price_of
from ..workbench import dabstep_build
from .adapters.base import fingerprint_with, probe_with
from .adapters.dabstep import DOCUMENTS, ENVIRONMENT, build_statements
from .budget import spent
from .engineer import EngineerAgent
from .eval.primitives import Task, new_meta
from .inquire import InquireAgent, model_version
from .kit.meter import Limits
from .trace import TraceRecorder, read_trace, summarize

DATA_DIR = "/app/data"
WORK_DIR = "/opt/brain"
DATABASE = f"{WORK_DIR}/dabstep.duckdb"

# Runs inside the container: one read-only query, printed as one line of JSON.
QUERY_SCRIPT = '''
import base64, json, os, sys
import duckdb
sql, limit = base64.b64decode(sys.argv[1]).decode(), int(sys.argv[2])
try:
    con = duckdb.connect(sys.argv[3], read_only=True)
    if os.path.exists("/opt/brain/views.sql"):  # the layer's own datasets, when the layer is given
        con.execute(open("/opt/brain/views.sql").read())
    cursor = con.execute(sql)
    columns = [d[0] for d in cursor.description or []]
    rows = cursor.fetchall() if limit < 0 else cursor.fetchmany(limit + 1)
    more = limit >= 0 and len(rows) > limit
    print(json.dumps({"columns": columns, "rows": rows if limit < 0 else rows[:limit], "more": more}, default=str))
except Exception as exc:
    print(json.dumps({"error": f"{type(exc).__name__}: {exc}"}))
'''

QUESTION = re.compile(
    r"Here is the question you need to answer:\s*(?P<question>.*?)\s*"
    r"Here are the guidelines you MUST follow when answering the question above:\s*(?P<guidelines>.*?)\s*"
    r"Before answering the question", re.S)


class ContainerError(RuntimeError):
    """A command the agent needs did not work inside the task's container."""


def statement_from(instruction: str) -> str:
    """The question in the words our own runner uses, so that both runners ask the same thing."""
    found = QUESTION.search(instruction)
    if not found:
        return instruction.strip()
    return f"{found['question'].strip()}\n\nHow to write the answer: {found['guidelines'].strip()}"


class ContainerQuery:
    """A read-only query function whose queries run inside the task's container."""

    def __init__(self, environment: BaseEnvironment, loop: asyncio.AbstractEventLoop,
                 database: str = DATABASE, timeout: int = 120):
        self.environment, self.loop, self.database, self.timeout = environment, loop, database, timeout

    def _run(self, sql: str, limit: int) -> dict:
        encoded = base64.b64encode(sql.encode()).decode()
        future = asyncio.run_coroutine_threadsafe(
            self.environment.exec(f"python3 {WORK_DIR}/query.py {encoded} {limit} {self.database}",
                                  timeout_sec=self.timeout), self.loop)
        result = future.result(timeout=self.timeout + 30)
        try:
            out = json.loads((result.stdout or "").strip().splitlines()[-1])
        except (IndexError, json.JSONDecodeError):
            raise ContainerError(f"the query did not run in the container: {(result.stderr or result.stdout or '')[:300]}") from None
        if "error" in out:
            raise RuntimeError(out["error"])
        return out

    def __call__(self, sql: str) -> list[tuple]:
        return [tuple(row) for row in self._run(sql, -1)["rows"]]

    def table(self, sql: str, max_rows: int) -> tuple[list[str], list[tuple], bool]:
        out = self._run(sql, max_rows)
        return out["columns"], [tuple(row) for row in out["rows"]], out["more"]


class ContainerShell:
    """A shell whose commands run inside the task's container, starting in /app."""

    def __init__(self, environment: BaseEnvironment, loop: asyncio.AbstractEventLoop, cwd: str = "/app"):
        self.environment, self.loop, self.cwd = environment, loop, cwd

    def __call__(self, command: str, timeout: int) -> tuple[str, int]:
        future = asyncio.run_coroutine_threadsafe(
            self.environment.exec(command, cwd=self.cwd, timeout_sec=timeout), self.loop)
        try:
            result = future.result(timeout=timeout + 30)
        except Exception as exc:  # a command that outlives its limit is a result the model can act on
            future.cancel()
            return f"the command did not finish within {timeout} seconds ({type(exc).__name__})", 124
        return "\n".join(part for part in (result.stdout, result.stderr) if part), result.return_code


async def _exec(environment: BaseEnvironment, command: str, timeout: int = 300) -> str:
    result = await environment.exec(command, timeout_sec=timeout)
    if result.return_code != 0:
        raise ContainerError(f"`{command[:80]}` failed in the container: {(result.stderr or result.stdout or '')[-400:]}")
    return result.stdout or ""


_INLINE_LIMIT = 100_000  # characters of base64 that fit in one command line


async def _put(environment: BaseEnvironment, path: str, text: str) -> None:
    """Write a text file into the container. A large one goes through Harbor's upload, because a
    command line has a length limit: a discovered layer for a large project went over it."""
    encoded = base64.b64encode(text.encode()).decode()
    if len(encoded) <= _INLINE_LIMIT:
        await _exec(environment, f"mkdir -p $(dirname {path}) && echo {encoded} | base64 -d > {path}")
        return
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        local = Path(tmp) / Path(path).name
        local.write_text(text, encoding="utf-8")
        await _exec(environment, f"mkdir -p $(dirname {path})")
        await environment.upload_file(local, path)


SELF_DISCOVERY = (
    "Before you change anything, discover. Find the tables and models your ticket touches. Learn what matters for it: "
    "the grain of each table, measures that are running totals, joins that duplicate rows, dates with gaps, how the "
    "project defines the terms in the ticket. Use `bash` to run queries or small Python programs in the sandbox. Record "
    "each finding in the layer with `note`, `key`, `join`, `metric` or `describe`; each is checked against the data, so "
    "give a note an evidence query. Then solve the ticket with what you found. Keep discovery short: it uses the same "
    "budget as the work.\n")


# Layers prepared before any task, one per project, in brains/ade/<database>/: the structure and the
# project's own declarations (documented), and that with the agents' parts (built). Alpha A17.
PREPARED = {"documented": "documented.yaml", "built": "semantic_model.yaml", "learned": "learned.yaml",
            "programmatic": "programmatic.yaml"}

# What the agent changed in /app is kept beside its trace. Large inputs and outputs of tools are left out.
_SNAPSHOT_EXCLUDES = ("*.duckdb", "*.duckdb.wal", "target", "logs", "dbt_packages", "layer", "data", "__pycache__")
_SNAPSHOT = f"{WORK_DIR}/before"


async def _snapshot_app(environment: BaseEnvironment) -> None:
    excludes = " ".join(f"--exclude='{e}'" for e in _SNAPSHOT_EXCLUDES)
    await environment.exec(f"rm -rf {_SNAPSHOT} && mkdir -p {_SNAPSHOT} && cd /app && tar {excludes} -cf - . "
                           f"| tar -xf - -C {_SNAPSHOT}", timeout_sec=120)


async def _save_changes(environment: BaseEnvironment, logs_dir: Path, limit: int = 200_000) -> None:
    excludes = " ".join(f"--exclude='{e}'" for e in _SNAPSHOT_EXCLUDES)
    try:
        result = await environment.exec(f"diff -ruN {excludes} {_SNAPSHOT} /app", timeout_sec=120)
        text = result.stdout or ""
        if len(text) > limit:
            text = text[:limit] + f"\n... [{len(text) - limit} more characters]\n"
        (logs_dir / "changes.diff").write_text(text, encoding="utf-8")
    except Exception as exc:  # the diff is for reading afterwards; a failure here must not fail the run
        (logs_dir / "changes.diff").write_text(f"no diff: {type(exc).__name__}: {exc}\n", encoding="utf-8")


def _base_prompt(kind: str, layer_first: bool) -> str | None:
    """The system prompt for one workflow, with the layer-first paragraph when the layer is the default
    path. None keeps the agent's own default (the engineer prompt, no paragraph)."""
    if kind == "engineer" and not layer_first:
        return None
    here = Path(__file__).parent / "engineer"
    name = "prompt_analyst.md" if kind == "analyst" else "prompt.md"
    text = (here / name).read_text(encoding="utf-8")
    return text + ("\n" + (here / "layer_first.md").read_text(encoding="utf-8") if layer_first else "")


def _task_name(logs_dir: Path) -> str:
    """The task's full name: Harbor shortens it in the trial's folder, and keeps it in the trial's config."""
    config = logs_dir.parent / "config.json"
    if config.exists():
        path = json.loads(config.read_text(encoding="utf-8")).get("task", {}).get("path")
        if path:
            return Path(path).name
    return logs_dir.parent.name.split("__")[0]


TASK_LAYERS = ROOT / "brains" / "ade-tasks"  # one layer for each task, built in that task's container after setup


def _priced_model(name: str, runs: Path, per_task: float, budget: float):
    """The model and its prices, or an error when the money limit could not hold."""
    load_env()
    prices = price_of(name)
    if prices is None:
        raise ValueError(f"no price known for {name!r}, so the money limit cannot hold; add it to models.PRICES")
    already = spent(runs, name)
    if already + per_task > budget:
        raise RuntimeError(f"${already:.4f} already spent on {name}; the budget is ${budget:.2f}")
    return make_model(name, timeout=120, max_retries=2), prices


def _write_record(logs_dir: Path, task: Task, setting, fingerprint: str, final: str | None, stopped: str | None,
                  context: AgentContext, extra: dict | None = None) -> None:
    """What Harbor's own files do not hold: our setting, our costs, and the run's identity.

    ``record.json`` carries the same ``setting`` and ``cost`` fields as our own records, so
    one ledger counts both runners' spending. ``bh harbor-collect`` joins it with Harbor's verdict.
    """
    counts = summarize(read_trace(logs_dir / "trace.jsonl"))
    context.n_input_tokens, context.n_output_tokens = counts["tokens_in"], counts["tokens_out"]
    context.cost_usd = counts["usd"]
    context.metadata = {"stopped": stopped, "brain": setting.brain, "model_calls": counts["model_calls"], **(extra or {})}
    (logs_dir / "record.json").write_text(json.dumps({
        "task": task.model_dump(), "setting": setting.model_dump(), "final": final, "stopped": stopped,
        "meta": new_meta(0, fingerprint).model_dump(mode="json"),
        "cost": {"usd": counts["usd"], "tokens_in": counts["tokens_in"], "tokens_out": counts["tokens_out"],
                 "model_calls": counts["model_calls"], "tool_calls": sum(counts["tool_calls"].values())},
        **(extra or {}),
    }, indent=2) + "\n", encoding="utf-8")


class BrainInquire(BaseAgent):
    """``layer`` is none, read or compiled: how much of the semantic layer the agent is given."""

    @staticmethod
    def name() -> str:
        return "brain-inquire"

    def version(self) -> str | None:
        return __version__

    def __init__(self, *args, layer: str = "none", semantic_model: str | None = None,
                 max_model_calls: int = 30, max_tool_calls: int = 40, max_seconds: float = 600.0,
                 max_usd: float = 0.10, budget: float = 5.0, runs: str | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.layer = layer
        self.semantic_path = Path(semantic_model) if semantic_model else ROOT / "brains" / "dabstep" / "semantic_model.yaml"
        self.limits = Limits(model_calls=int(max_model_calls), tool_calls=int(max_tool_calls),
                             seconds=float(max_seconds), usd=float(max_usd))
        self.budget = float(budget)
        self.runs = Path(runs) if runs else ROOT / "runs"

    async def setup(self, environment: BaseEnvironment) -> None:
        """Give the container DuckDB, and build the database from the task's own files."""
        await _exec(environment, "python3 -c 'import duckdb' 2>/dev/null || "
                                      "pip3 install --quiet duckdb --break-system-packages", timeout=600)
        build = "import duckdb\ncon = duckdb.connect(%r)\n" % DATABASE + "".join(
            f"con.execute({statement!r})\n" for statement in build_statements(DATA_DIR)) + "con.close()\n"
        await _put(environment, f"{WORK_DIR}/build.py", build)
        await _put(environment, f"{WORK_DIR}/query.py", QUERY_SCRIPT)
        await _exec(environment, f"rm -f {DATABASE} && python3 {WORK_DIR}/build.py", timeout=600)

    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        name = self.model_name or ""
        model, prices = _priced_model(name, self.runs, self.limits.usd, self.budget)
        run_query = ContainerQuery(environment, asyncio.get_running_loop())
        documents = [(doc, await _exec(environment, f"cat {DATA_DIR}/{doc}")) for doc in DOCUMENTS]
        agent = InquireAgent(
            model, load_model(self.semantic_path), model_version(self.semantic_path),
            layer=self.layer, documents=documents, limits=self.limits, price_in=prices[0], price_out=prices[1])
        setting = agent.setting(f"{self.layer}/{name}/harbor")
        # Harbor names a trial's folder after the task, with a random suffix.
        task = Task(id=self.logs_dir.parent.name.split("__")[0], environment=ENVIRONMENT, operation="inquire",
                    statement=statement_from(instruction), split="development")
        found: dict = {}

        def work() -> str | None:
            profile = probe_with(run_query, ENVIRONMENT)
            found["fingerprint"] = profile.fingerprint
            with TraceRecorder(self.logs_dir / "trace.jsonl") as trace:
                trace.step("note", "run", task=task.id, setting=setting.name, fingerprint=profile.fingerprint,
                           runner="harbor")
                return agent(task, profile, run_query, trace)

        try:
            answer = await asyncio.to_thread(work)
        except Exception as exc:  # the record keeps the cost of a run that ended in an error
            _write_record(self.logs_dir, task, setting, found.get("fingerprint", ""), None, agent.stopped, context,
                          {"answer": None, "layer": self.layer, "run_error": f"{type(exc).__name__}: {exc}"[:300]})
            raise
        await _put(environment, "/app/answer.txt", answer or "")
        _write_record(self.logs_dir, task, setting, found.get("fingerprint", ""), answer, agent.stopped, context,
                      {"answer": answer, "layer": self.layer})


class BrainEngineer(BaseAgent):
    """Does one build task through a shell in the container.

    ``layer`` is none, read, compiled, discover, documented or built. Read and compiled give a
    semantic model we wrote (``semantic_model``). Discover finds one at setup from the container's
    database. Documented and built take the project's layer prepared before any task
    (``PREPARED``). The last three give it as the read condition does.
    """

    @staticmethod
    def name() -> str:
        return "brain-engineer"

    def version(self) -> str | None:
        return __version__

    def __init__(self, *args, layer: str = "none", semantic_model: str | None = None, graph: str = "floor",
                 max_model_calls: int = 40, max_tool_calls: int = 60, max_seconds: float = 900.0,
                 max_usd: float = 0.15, budget: float = 5.0, runs: str | None = None, database: str | None = None,
                 environment_name: str | None = None, org_layer: str = "org-sol", prompt: str = "engineer",
                 layer_first: bool = False, **kwargs):
        super().__init__(*args, **kwargs)
        self.layer, self.graph = layer, graph
        self.prompt_kind = prompt  # "engineer" for building work, "analyst" for answering from files
        self.layer_first = str(layer_first).lower() in ("1", "true", "yes")  # the layer is the default path
        self.org_layer = org_layer  # with layer=org: brains/ade/<project>/<org_layer>.yaml, the one-time layer
        self.discovered: dict = {}
        # The database the layer is about, inside the container. Needed only when the layer is given.
        self.database = database or dabstep_build.DATABASE
        self.environment_name = environment_name
        self.semantic_path = Path(semantic_model) if semantic_model else ROOT / "brains" / "dabstep" / "semantic_model.yaml"
        self.limits = Limits(model_calls=int(max_model_calls), tool_calls=int(max_tool_calls),
                             seconds=float(max_seconds), usd=float(max_usd))
        self.budget = float(budget)
        self.runs = Path(runs) if runs else ROOT / "runs"

    async def setup(self, environment: BaseEnvironment) -> None:
        """The task's image already holds the database. Our query helper is added and, when the
        layer is given, the layer itself: for the bridge's tools, and as files a script can use."""
        await _put(environment, f"{WORK_DIR}/query.py", QUERY_SCRIPT)
        await _snapshot_app(environment)
        if self.layer == "discover":
            self.semantic_path = await self._discover(environment)
        elif self.layer == "org":  # the one-time layer of the whole estate, filtered to what this container holds
            import yaml

            from .discover.builder import filter_to

            found = (await _exec(environment, "ls /app/*.duckdb 2>/dev/null | head -1")).strip()
            if not found:
                raise ContainerError("no DuckDB file in /app")
            self.database = found
            listing = await _exec(environment, "python3 -c \"import duckdb; c = duckdb.connect('" + found + "', read_only=True); "
                                               "print(chr(10).join(r[0] for r in c.execute('select table_name from "
                                               "information_schema.tables').fetchall()))\"")
            whole = ROOT / "brains" / "ade" / Path(found).stem / f"{self.org_layer}.yaml"
            if not whole.exists():
                raise ContainerError(f"no one-time layer at {whole}")
            doc, dropped = filter_to(yaml.safe_load(whole.read_text(encoding="utf-8")), set(listing.split()))
            path = self.logs_dir / "org_filtered.yaml"
            path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
            load_model(path)
            (self.logs_dir / "org_dropped.json").write_text(json.dumps(dropped))
            self.semantic_path = path
            await _put(environment, "/app/layer/semantic_model.yaml", path.read_text(encoding="utf-8"))
        elif self.layer == "self":  # code builds a layer from this container; the agent discovers more, then solves
            self.semantic_path = await self._self_layer(environment)
        elif self.layer == "task":  # the layer built for this task in its own container after setup
            found = (await _exec(environment, "ls /app/*.duckdb 2>/dev/null | head -1")).strip()
            if not found:
                raise ContainerError("no DuckDB file in /app")
            self.database = found
            self.semantic_path = TASK_LAYERS / _task_name(self.logs_dir) / "programmatic.yaml"
            if not self.semantic_path.exists():
                raise ContainerError(f"no layer built for this task at {self.semantic_path}")
            await _put(environment, "/app/layer/semantic_model.yaml", self.semantic_path.read_text(encoding="utf-8"))
        elif self.layer == "lake":  # a data lake's one-time layer (KramaBench): brains/kramabench/<domain>/<org_layer>.yaml
            domain = _task_name(self.logs_dir).split("-")[1]
            self.semantic_path = ROOT / "brains" / "kramabench" / domain / f"{self.org_layer}.yaml"
            if not self.semantic_path.exists():
                raise ContainerError(f"no lake layer at {self.semantic_path}")
            await _put(environment, "/app/layer/semantic_model.yaml", self.semantic_path.read_text(encoding="utf-8"))
        elif self.layer in PREPARED:  # a layer built before any task, from the project as shipped (alpha A17)
            found = (await _exec(environment, "ls /app/*.duckdb 2>/dev/null | head -1")).strip()
            if not found:
                raise ContainerError("no DuckDB file in /app to find the project's layer by")
            self.database = found
            self.semantic_path = ROOT / "brains" / "ade" / Path(found).stem / PREPARED[self.layer]
            if not self.semantic_path.exists():
                raise ContainerError(f"no prepared layer at {self.semantic_path}")
            await _put(environment, "/app/layer/semantic_model.yaml", self.semantic_path.read_text(encoding="utf-8"))
        elif self.layer != "none":
            from ..brain.semantic import view_statements

            views = "".join(f"{statement};\n" for statement in view_statements(load_model(self.semantic_path)))
            await _put(environment, f"{WORK_DIR}/views.sql", views)
            await _put(environment, "/app/layer/views.sql", views)
            await _put(environment, "/app/layer/semantic_model.yaml", self.semantic_path.read_text(encoding="utf-8"))

    async def _self_layer(self, environment: BaseEnvironment) -> Path:
        """The layer code builds from this container after setup, and a builder the agent may extend.
        The database and the project are copied to the host; the agent's edits are checked there."""
        import tarfile
        import tempfile

        import yaml

        from .connect import ReadOnlyDuckDB
        from .discover.builder import Builder, documented_layer, project_facts

        found = (await _exec(environment, "ls /app/*.duckdb 2>/dev/null | head -1")).strip()
        if not found:
            raise ContainerError("no DuckDB file in /app")
        self.database = found
        self._tmp = Path(tempfile.mkdtemp(prefix="brain-self-"))
        excludes = " ".join(f"--exclude='{e}'" for e in ("*.duckdb", "*.duckdb.wal", "target", "logs", "layer", "__pycache__"))
        await _exec(environment, f"cd /app && tar {excludes} -czf /tmp/brain-app.tgz .", timeout=300)
        await environment.download_file("/tmp/brain-app.tgz", self._tmp / "app.tgz")
        db = self._tmp / Path(found).name
        await environment.download_file(found, db)
        (self._tmp / "project").mkdir()
        with tarfile.open(self._tmp / "app.tgz") as archive:
            archive.extractall(self._tmp / "project", filter="data")
        self._facts = project_facts(self._tmp / "project")
        with ReadOnlyDuckDB(db) as run:
            doc = documented_layer(run, re.sub(r"\W+", "_", Path(found).stem).strip("_").lower(), self._facts)
        path = self.logs_dir / "documented.yaml"
        path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
        load_model(path)
        self._builder = Builder(path, db)
        await _put(environment, "/app/layer/semantic_model.yaml", path.read_text(encoding="utf-8"))
        return path

    async def _discover(self, environment: BaseEnvironment) -> Path:
        """The layer from the environment alone: the database in /app is copied out, profiled
        with no model, and the Ossie document is kept beside the logs and put in /app/layer."""
        import tempfile
        import time

        import yaml

        from .connect import ReadOnlyDuckDB
        from .discover.estate import discover_layer

        found = (await _exec(environment, "ls /app/*.duckdb 2>/dev/null | head -1")).strip()
        if not found:
            raise ContainerError("no DuckDB file in /app to discover a layer from")
        self.database = found
        started = time.perf_counter()
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / Path(found).name
            await environment.download_file(found, local)
            with ReadOnlyDuckDB(local) as run_query:
                doc = discover_layer(run_query, re.sub(r"\W+", "_", Path(found).stem).strip("_").lower())
        path = self.logs_dir / "semantic_model.yaml"
        path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
        load_model(path)  # a draft that is not valid Ossie stops here, before the agent starts
        self.discovered = {"seconds": round(time.perf_counter() - started, 1), "database": found,
                           "datasets": len(doc["datasets"]), "keys": sum(1 for d in doc["datasets"] if d.get("primary_key")),
                           "joins": len(doc.get("relationships", []))}
        await _put(environment, "/app/layer/semantic_model.yaml", path.read_text(encoding="utf-8"))
        return path

    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        name = self.model_name or ""
        model, prices = _priced_model(name, self.runs, self.limits.usd, self.budget)
        loop = asyncio.get_running_loop()
        shell = ContainerShell(environment, loop)
        run_query = (ContainerQuery(environment, loop, database=self.database)
                     if self.layer not in ("none", "lake") else None)  # a lake has no database to query
        extra, prompt = None, _base_prompt(self.prompt_kind, self.layer_first and self.layer != "none")
        if self.layer == "self":
            from .connect import ReadOnlyDuckDB
            from .discover.builder import proposer_tools
            from .engineer.agent import PROMPT_PATH

            self._db_handle = ReadOnlyDuckDB(self._builder.db_path)
            self._builder._query_fn = self._db_handle
            keep = {"note", "key", "join", "metric", "describe", "skill"}
            extra = [t for t in proposer_tools(self._builder, self._facts, "self") if t.name in keep]
            prompt = (prompt or PROMPT_PATH.read_text(encoding="utf-8")) + "\n" + SELF_DISCOVERY
        agent = EngineerAgent(
            model, load_model(self.semantic_path), model_version(self.semantic_path),
            layer="read" if self.layer in ("discover", "task", "self", "org", "lake") or self.layer in PREPARED else self.layer,
            limits=self.limits, price_in=prices[0], price_out=prices[1], graph=self.graph, extra_tools=extra,
            with_sql=self.layer != "lake",
            prompt=prompt)
        arm = f"lake-{self.org_layer}" if self.layer == "lake" else self.layer  # two lake layers are two arms
        arm += "-first" if self.layer_first and self.layer != "none" else ""
        arm += "-analyst" if self.prompt_kind == "analyst" else ""
        setting = agent.setting(f"{arm}/{name}" + ("/deep" if self.graph == "deep" else ""))
        task_name = self.logs_dir.parent.name.split("__")[0]
        levels = {f"{dabstep_build.ENVIRONMENT}-{t.id}": t.level for t in dabstep_build.TASKS}
        environment_name = self.environment_name or (dabstep_build.ENVIRONMENT if task_name in levels else task_name.rsplit("-", 1)[0])
        task = Task(id=task_name, environment=environment_name, operation="engineer",
                    statement=instruction.strip(), split="development", tags={"level": levels.get(task_name, "")})
        found: dict = {}

        def work() -> str:
            # Without the layer the agent has only a shell, and no database is opened for it.
            found["fingerprint"] = fingerprint_with(run_query) if run_query is not None else ""
            with TraceRecorder(self.logs_dir / "trace.jsonl") as trace:
                trace.step("note", "run", task=task.id, setting=setting.name, fingerprint=found["fingerprint"],
                           runner="harbor")
                if self.layer == "discover":
                    trace.step("note", "discover", **self.discovered)
                return agent(task, shell, run_query, trace)

        try:
            final = await asyncio.to_thread(work)
        except Exception as exc:  # the record keeps the cost of a run that ended in an error
            _write_record(self.logs_dir, task, setting, found.get("fingerprint", ""), None, agent.stopped, context,
                          {"layer": self.layer, "run_error": f"{type(exc).__name__}: {exc}"[:300]})
            await _save_changes(environment, self.logs_dir)
            raise
        await _save_changes(environment, self.logs_dir)
        extra_record = {}
        if self.layer == "self":
            self._builder.editor.save(self.logs_dir / "self_layer.yaml", "# The layer after the agent's own discovery.")
            (self.logs_dir / "self_parts.json").write_text(json.dumps([p.__dict__ for p in self._builder.parts], indent=1, default=str))
            extra_record = {"self_parts": len(self._builder.parts)}
            self._db_handle.close()
        _write_record(self.logs_dir, task, setting, found.get("fingerprint", ""), final, agent.stopped, context,
                      {"layer": self.layer, **({"discovered": self.discovered} if self.layer == "discover" else {}), **extra_record})


class BrainBuilder(BaseAgent):
    """Builds one task's layer in that task's container, after its setup: the estate the solving
    agent will see. It copies the database and the project out of the container and runs the
    builder with code, programs and agents (alpha A17). It never reads the ticket: ``run`` ignores
    its instruction. It changes nothing in /app, so Harbor's verdict on its trial means nothing.
    """

    @staticmethod
    def name() -> str:
        return "brain-builder"

    def version(self) -> str | None:
        return __version__

    def __init__(self, *args, budget: float = 40.0, max_usd: float = 0.40, runs: str | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.budget, self.max_usd = float(budget), float(max_usd)
        self.runs = Path(runs) if runs else ROOT / "runs"

    async def setup(self, environment: BaseEnvironment) -> None:
        return None

    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        import tarfile
        import tempfile

        from .discover.builder import build

        name = self.model_name or ""
        model, prices = _priced_model(name, self.runs, self.max_usd, self.budget)
        task = _task_name(self.logs_dir)
        found = (await _exec(environment, "ls /app/*.duckdb 2>/dev/null | head -1")).strip()
        if not found:
            raise ContainerError("no DuckDB file in /app")
        excludes = " ".join(f"--exclude='{e}'" for e in ("*.duckdb", "*.duckdb.wal", "target", "logs", "layer", "__pycache__"))
        await _exec(environment, f"cd /app && tar {excludes} -czf /tmp/brain-app.tgz .", timeout=300)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            await environment.download_file("/tmp/brain-app.tgz", tmp / "app.tgz")
            await environment.download_file(found, tmp / Path(found).name)
            (tmp / "project").mkdir()
            with tarfile.open(tmp / "app.tgz") as archive:
                archive.extractall(tmp / "project", filter="data")
            record = await asyncio.to_thread(
                build, tmp / "project", tmp / Path(found).name, TASK_LAYERS / task, model, prices[0], prices[1],
                None, None, self.logs_dir, True)
        context.cost_usd = record["usd"]
        context.metadata = {"task": task, "kept": record["kept"], "refuted": record["refuted"]}
        (self.logs_dir / "record.json").write_text(json.dumps({
            "task": {"id": task}, "setting": {"name": "task-build", "models": {"build": name}},
            "cost": {"usd": record["usd"], "model_calls": record["model_calls"]}, "built": True}, indent=2) + "\n")


class ReplayAnswers(BaseAgent):
    """Writes an answer that was already given, so that Harbor's verifier judges it.

    It calls no model. We use it to ask one question: do our own judge and Harbor's verifier
    agree on the same answers? ``answers`` is a JSON file that maps a task name to an answer.
    """

    @staticmethod
    def name() -> str:
        return "replay-answers"

    def version(self) -> str | None:
        return __version__

    def __init__(self, *args, answers: str, **kwargs):
        super().__init__(*args, **kwargs)
        self.answers = json.loads(Path(answers).read_text(encoding="utf-8"))

    async def setup(self, environment: BaseEnvironment) -> None:
        return None

    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        answer = self.answers.get(self.logs_dir.parent.name.split("__")[0]) or ""
        encoded = base64.b64encode(answer.encode()).decode()
        await environment.exec(f"echo {encoded} | base64 -d > /app/answer.txt")
        context.metadata = {"answer": answer, "replayed": True}
