"""Command line. Run ``bh --help``."""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import __version__
from .config import ROLE_VARS, ROOT, ConfigError, key_status, load_env, model_for

PACKAGES = (
    "langgraph", "langchain", "langchain_openai", "langchain_openrouter",
    "pydantic", "yaml", "duckdb", "dotenv",
)


def _row(name: str, ok: bool | None, note: str = "") -> None:
    mark = {True: "ok  ", False: "MISS", None: "--  "}[ok]
    print(f"  {mark}  {name:<28} {note}")


def cmd_doctor(_args) -> int:
    """Report what is ready and what is missing. Never prints a key's value."""
    env_path = load_env()
    print(f"brainharness {__version__}   root: {ROOT}\n")

    print("Python and packages")
    _row("python >= 3.10", sys.version_info >= (3, 10), sys.version.split()[0])
    for pkg in PACKAGES:
        _row(pkg, importlib.util.find_spec(pkg) is not None)

    print("\nKeys (set or not; values are never shown)")
    _row(".env file", env_path.exists(), str(env_path.name))
    for name, is_set in key_status().items():
        _row(name, is_set if is_set else None, "" if is_set else "not set")
    if not any(key_status()[k] for k in ("OPENROUTER_API_KEY", "OPENAI_API_KEY")):
        print("        -> add OPENROUTER_API_KEY or OPENAI_API_KEY to .env before any model call")

    print("\nModel for each role")
    for role, var in ROLE_VARS.items():
        name = model_for(role)
        _row(f"{role} ({var})", True if name else None, name or "not set")

    print("\nFor the first benchmark")
    _row("docker", shutil.which("docker") is not None)
    try:
        mem = subprocess.run(
            ["docker", "info", "--format", "{{.MemTotal}}"], capture_output=True, text=True, timeout=10
        ).stdout.strip()
        if mem.isdigit():
            gb = int(mem) / 1e9
            _row("docker memory", gb >= 8.5, f"{gb:.1f} GB assigned; one task asks for 8 GB")
    except (OSError, subprocess.SubprocessError):
        _row("docker memory", None, "could not ask docker")
    _row("git-lfs", shutil.which("git-lfs") is not None, "needed to fetch the warehouse file")
    free_gb = shutil.disk_usage(ROOT).free / 1e9
    _row("disk free", free_gb >= 30, f"{free_gb:.0f} GB free; one task asks for 10 GB of storage")
    return 0


def cmd_mini_shop(args) -> int:
    from .workbench import mini_shop

    path = mini_shop.build(Path(args.path), seed=args.seed)
    print(f"built {path} (seed {args.seed})")
    return 0


def cmd_model_check(args) -> int:
    """One tiny call to confirm a key and a model name work. Costs a fraction of a cent."""
    from .models import get_model, provider_for

    try:
        # A time limit and no retries: a check that hangs tells us nothing.
        model = get_model(args.role, timeout=40, max_retries=0)
    except ConfigError as exc:
        print(f"not ready: {exc}")
        return 1
    name = model_for(args.role)
    started = time.time()
    try:
        reply = model.invoke("Reply with the single word: ready")
    except Exception as exc:  # the provider's own error is the useful part
        print(f"{args.role}: {name} via {provider_for(name)} failed after {time.time() - started:.1f}s")
        print(f"{type(exc).__name__}: {str(exc)[:300]}")
        return 1
    usage = reply.usage_metadata or {}
    print(f"{args.role}: {name} via {provider_for(name)} answered in {time.time() - started:.1f}s")
    print(f"reply: {reply.text.strip()[:40]!r}")
    print(f"tokens: {usage.get('input_tokens', '?')} in, {usage.get('output_tokens', '?')} out")
    return 0


def _print_findings(steps: list[dict]) -> None:
    from .harness.diagnose import diagnose

    findings = diagnose(steps)
    print(f"\nFindings from the trace ({len(findings)})")
    if not findings:
        print("  none")
    for f in findings:
        print(f"  {f.detector:<20} look at: {f.look_at:<16} {f.message}")


def _print_record(record, run_dir: Path) -> None:
    from .harness.trace import read_trace

    d = record.verdict.details
    print(f"{record.task.id}   setting: {record.setting.name}   seed: {record.meta.seed}   synthetic data")
    print(f"  environment   {record.meta.environment_fingerprint}   harness {record.meta.harness_version}")
    print(f"  recall        {record.verdict.score:.2f}  ({len(d['matched'])} of {len(d['matched']) + len(d['missed'])} known truths)")
    print(f"  missed        {', '.join(d['missed']) or 'none'}")
    print(f"  extra         {len(d['extra'])} admitted statements that are not among the known truths")
    for name in d["extra"]:
        print(f"                  {name}")
    cost = record.cost
    tokens = f", {cost.tokens_in} tokens in, {cost.tokens_out} out" if cost.model_calls else ""
    money = f", ${cost.usd:.4f}" if cost.usd else ""
    print(f"  cost          {cost.tool_calls} tool calls, {cost.model_calls} model calls{tokens}{money}, {cost.seconds:.2f} s")
    if "run_error" in d:
        print(f"  RUN ERROR     {d['run_error']}")
    _print_findings(read_trace(run_dir / "trace.jsonl"))
    print(f"\nrun folder: {run_dir}")


def _mini_shop(seed: int):
    from .harness.adapters import MiniShopAdapter

    return MiniShopAdapter(ROOT / "workbench" / "out" / f"mini_shop_s{seed}.duckdb", seed=seed)


def cmd_recover(args) -> int:
    """Run the mechanical Discover baseline on the mini-shop and score it against what we built in."""
    from .harness.adapters.mini_shop import RECOVER
    from .harness.discover import discover_mechanical
    from .harness.eval import RecordStore, Setting
    from .harness.runner import new_run_id, run_discover

    runs = Path(args.runs)
    setting = Setting(name="mechanical", agent="mechanical-baseline")
    run_dir = runs / new_run_id("mini-shop", args.seed)
    record = run_discover(_mini_shop(args.seed), RECOVER, setting, discover_mechanical, run_dir, seed=args.seed)
    RecordStore(runs / "records.jsonl").append(record)
    _print_record(record, run_dir)
    return 0


def cmd_discover(args) -> int:
    """Run the Discover agent (the floor of the kit) on the mini-shop with a real model. Costs money."""
    from .harness.adapters.mini_shop import RECOVER
    from .harness.discover import DiscoverAgent
    from .harness.eval import RecordStore
    from .harness.kit import Limits
    from .harness.runner import new_run_id, run_discover
    from .models import get_model

    try:
        model = get_model(args.role)
    except ConfigError as exc:
        print(f"not ready: {exc}")
        return 1
    limits = Limits(model_calls=args.max_model_calls, tool_calls=args.max_tool_calls,
                    seconds=args.max_seconds, usd=args.max_usd)
    agent = DiscoverAgent(model, RECOVER, limits, price_in=args.price_in, price_out=args.price_out, role=args.role)
    runs = Path(args.runs)
    run_dir = runs / new_run_id("mini-shop-agent", args.seed)
    record = run_discover(_mini_shop(args.seed), RECOVER, agent.setting(), agent, run_dir, seed=args.seed)
    RecordStore(runs / "records.jsonl").append(record)
    _print_record(record, run_dir)
    print(f"model: {record.setting.models}   stopped by: {agent.stopped or 'the model'}")
    return 1 if "run_error" in record.verdict.details else 0


def cmd_dabstep(args) -> int:
    """Build the DABstep database from the benchmark's context files."""
    from .harness.adapters import dabstep

    try:
        path = dabstep.build(args.context, args.db)
    except FileNotFoundError as exc:
        print(f"not ready: {exc}")
        print("download the context files of https://huggingface.co/datasets/adyen/DABstep into that folder")
        return 1
    profile = dabstep.DabstepAdapter(path, args.context).probe()
    print(f"built {path}   {profile.fingerprint}")
    for t in profile.tables:
        print(f"  {t.qualified:<32} {t.rows:>8} rows  {len(t.columns):>2} columns")
    return 0


def cmd_dabstep_split(args) -> int:
    """Draw DABstep's test set from the held-out questions, once, and write its ids down."""
    from datetime import date

    from .harness.adapters import DabstepAdapter

    adapter = DabstepAdapter(args.db)
    try:
        drawn = adapter.draw_test(args.easy, args.hard, args.seed)
    except FileExistsError as exc:
        print(f"not drawn: {exc}")
        return 1
    left = len(adapter.tasks("held-out"))
    print(f"test set drawn on {date.today()}: {drawn['easy']} easy and {drawn['hard']} hard, seed {drawn['seed']}, "
          f"from {drawn['from_held_out']} held-out questions. {left} stay held out.")
    print(f"written to {adapter.splits}")
    return 0


def cmd_estate(args) -> int:
    """The no-model stages of discovery on a large estate: inventory, lineage, keys, joins, a draft."""
    import time

    import yaml

    from .harness.connect import ReadOnlyDuckDB
    from .harness.discover import estate

    started = time.time()
    with ReadOnlyDuckDB(args.db) as run:
        inv = estate.inventory(run)
        exclude = set(args.exclude_schemas.split(",")) if args.exclude_schemas else set()
        source = [t for t in inv.of_kind("table") if t.schema not in exclude]
        reads, seen = estate.lineage(inv)
        in_code = {j for j in estate.joins_on_tables(inv, seen, estate.origins(inv, reads))
                   if not any(side.split(".", 1)[0] in {e.lower() for e in exclude} for side in j)}
        candidates = estate.candidate_keys(run, inv, source)
        chosen = estate.chosen_keys(candidates)
        joins, ambiguous = estate.candidate_joins(run, inv, chosen, in_code, source)
        judged = estate.judge_keys(chosen, estate.declared_keys(run, tuple(sorted({t.schema for t in source}))))
    pairs = {tuple(sorted((j.child, j.parent))): j for j in joins}
    kept = {p for p, j in pairs.items() if j.mostly()}
    print(f"inventory   {len(inv.tables)} relations: {len(inv.of_kind('table'))} tables, {len(inv.of_kind('view'))} views; "
          f"{len(source)} source tables, {sum(len(t.columns) for t in source)} columns")
    print(f"lineage     {sum(len(v) for v in reads.values())} reads by views; {len(in_code)} joins written in view code, between source tables")
    print(f"keys        {sum(len(c) for c in candidates.values())} columns unique and never missing; a key chosen for {len(chosen)} tables")
    print(f"            judged against declared primary keys, which the stages never read: {judged['right']} right, "
          f"{judged['wrong']} wrong, {judged['missed']} missed, of {judged['tables_with_a_declared_key']}")
    print(f"joins       {len(joins)} tested; {sum(j.holds for j in joins)} hold for every row, {len(kept)} for at least 95%; "
          f"{len(ambiguous)} key names still owned by more than one table")
    print(f"            of the {len(in_code)} joins written in code: {len(in_code & set(pairs))} proposed, {len(in_code & kept)} kept; "
          f"{len(kept - in_code)} kept that code never writes")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.safe_dump(estate.draft_model(args.name, inv, chosen, joins), sort_keys=False, width=120), encoding="utf-8")
    print(f"draft       written to {out}   [{time.time() - started:.0f} s, no model]")
    return 0


def cmd_semantic(args) -> int:
    """Show a semantic model, or check every part of it against the data."""
    from .brain.semantic import check_model, load_model, outline
    from .harness.connect import ReadOnlyDuckDB

    model = load_model(args.model)
    if args.action == "show":
        print(outline(model))
        return 0
    from .brain.semantic import view_statements

    with ReadOnlyDuckDB(args.db) as run:
        for statement in view_statements(model):  # the layer's own datasets, as temporary views
            run(statement)
        results = check_model(model, run)
    failed = [r for r in results if r.passed is False]
    skipped = [r for r in results if r.passed is None]
    for kind in ("dataset", "field", "key", "metric", "join"):
        group = [r for r in results if r.kind == kind]
        if not group:
            continue
        ok = sum(1 for r in group if r.passed)
        print(f"{kind + 's':<9} {ok} of {len(group)} pass")
        for r in group:
            if r.passed is not True or kind in ("key", "metric", "join"):
                mark = {True: "ok  ", False: "FAIL", None: "--  "}[r.passed]
                print(f"  {mark}  {r.name}  {r.detail}")
    print(f"\n{len(results) - len(failed) - len(skipped)} pass, {len(failed)} fail, {len(skipped)} not checked")
    return 1 if failed else 0


def cmd_dbt_emit(args) -> int:
    """Write an Ossie layer as dbt semantic models and metrics for one dbt project. No model, no database."""
    import collections
    import json

    import yaml

    from .harness.bridge.dbt_yaml import emit

    doc = yaml.safe_load(Path(args.layer).read_text(encoding="utf-8"))
    extras = yaml.safe_load(Path(args.extras).read_text(encoding="utf-8")) if args.extras else None
    result = emit(doc, Path(args.project), extras, row_counts=args.row_counts)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, text in result.files.items():
        (out / name).write_text(text, encoding="utf-8")
    (out / "report.json").write_text(json.dumps(result.report, indent=1), encoding="utf-8")
    report = result.report
    print("  ".join(f"{k.replace('_', ' ')} {v}" for k, v in report["counts"].items()))
    for section in ("renamed", "skipped"):
        tally = collections.Counter(item["kind"] for item in report[section])
        print(f"{section:<8} {sum(tally.values())}" + (f"  ({', '.join(f'{k} {n}' for k, n in tally.most_common())})" if tally else ""))
    print(f"written to {out}: {', '.join(result.files)} and report.json")
    return 0


def cmd_layer_check(args) -> int:
    """Rule 23 on one layer: load, validate, convert. Exit 0 only when all three pass. No model."""
    import json

    from .harness.layer_check import check_layer, render

    if not Path(args.layer).is_file():
        print(f"no layer file at {args.layer}")
        return 2
    check = check_layer(Path(args.layer), project=Path(args.project) if args.project else None,
                        lake=Path(args.lake) if args.lake else None)
    print(render(check))
    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(check.to_dict(), indent=1), encoding="utf-8")
        print(f"written to {out}")
    return 0 if check.verdict == "semantic layer" else 1


def cmd_inquire(args) -> int:
    """Answer DABstep questions with one model and one way of using the semantic layer. Costs money."""
    import threading
    from concurrent.futures import ThreadPoolExecutor

    from .brain.semantic import load_model
    from .harness.adapters import DabstepAdapter
    from .harness.budget import spent
    from .harness.eval import RecordStore
    from .harness.inquire import InquireAgent, model_version
    from .harness.kit import Limits
    from .harness.runner import new_run_id, run_inquire
    from .models import make_model, price_of, provider_for

    load_env()
    name = args.model_name or model_for(args.role)
    if not name:
        print(f"not ready: no model set for role {args.role!r}; set {ROLE_VARS[args.role]} in .env or pass --model-name")
        return 1
    prices = (args.price_in, args.price_out) if args.price_in is not None and args.price_out is not None else price_of(name)
    if prices is None:
        print(f"not ready: no price known for {name}. Pass --price-in and --price-out, so the money limit can hold.")
        return 1
    try:
        model = make_model(name, timeout=120, max_retries=2)
    except ConfigError as exc:
        print(f"not ready: {exc}")
        return 1

    adapter = DabstepAdapter(args.db)
    semantic = load_model(args.model)
    version = model_version(args.model)
    limits = Limits(model_calls=args.max_model_calls, tool_calls=args.max_tool_calls,
                    seconds=args.max_seconds, usd=args.max_usd_per_task)

    def agent() -> InquireAgent:
        return InquireAgent(model, semantic, version, layer=args.layer, documents=adapter.documents(),
                            limits=limits, price_in=prices[0], price_out=prices[1], role=args.role, graph=args.graph)

    setting = agent().setting(f"{args.layer}/{name}" + ("/deep" if args.graph == "deep" else ""))
    tasks = adapter.tasks(args.split)
    if args.level:
        tasks = [t for t in tasks if t.tags.get("level") == args.level]
    if args.ids:
        wanted = set(args.ids.split(","))
        tasks = [t for t in tasks if t.id in wanted]
    tasks = tasks[: args.limit] if args.limit else tasks

    runs = Path(args.runs) / args.label
    store = RecordStore(runs / "records.jsonl")
    # A run that ended in an error is done again; its record stays, and the later one counts.
    done = {(r.task.id, r.attempt) for r in store.load()
            if r.setting.name == setting.name and "run_error" not in r.verdict.details}
    todo = [(t, k) for t in tasks for k in range(1, args.attempts + 1) if (t.id, k) not in done]
    shared = provider_for(name) == "openrouter"  # the OpenRouter models share one key and one cap
    before = spent(args.runs, name, every_routed_model=shared)
    print(f"{setting.name}   brain {version}   use: {', '.join(setting.brain_use) or 'none'}   via {provider_for(name)}")
    print(f"{len(tasks)} tasks ({args.split}), {len(todo)} runs to do, {len(done)} already recorded in {runs}")
    whose = "the OpenRouter models" if shared else name
    print(f"spent on {whose} so far: ${before:.4f} of ${args.budget:.2f}   at most ${args.max_usd_per_task:.2f} a task")
    if not todo:
        return 0

    profile = adapter.probe()
    lock = threading.Lock()
    state = {"spent": before, "held": 0.0, "skipped": 0}

    def one(item) -> None:
        task, attempt = item
        with lock:
            # The ledger is read again for every task. Another process may be spending on the
            # same cap, and a figure read once at the start let two of them pass it together.
            on_disk = spent(args.runs, name, every_routed_model=shared)
            if max(state["spent"], on_disk + state["held"]) + args.max_usd_per_task > args.budget:
                state["skipped"] += 1
                return
            state["spent"] += args.max_usd_per_task  # held until the real cost is known
            state["held"] += args.max_usd_per_task
        run_dir = runs / new_run_id(f"{task.id}-{args.layer}{'-deep' if args.graph == 'deep' else ''}", attempt)
        record = run_inquire(adapter, task, setting, agent(), run_dir, seed=attempt, profile=profile)
        record = record.model_copy(update={"attempt": attempt})
        (run_dir / "record.json").write_text(record.model_dump_json(indent=2) + "\n", encoding="utf-8")
        with lock:
            state["spent"] += record.cost.usd - args.max_usd_per_task
            state["held"] -= args.max_usd_per_task
            store.append(record)
            mark = {True: "pass", False: "FAIL", None: "--  "}[record.verdict.passed]
            error = "  RUN ERROR" if "run_error" in record.verdict.details else ""
            print(f"  {mark}  {task.id:<18} {task.tags.get('level', ''):<5} {record.cost.model_calls:>2} model calls  "
                  f"{record.cost.tokens_in:>7} in  ${record.cost.usd:.4f}  {record.cost.seconds:>5.0f} s{error}", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(one, todo))
    if state["skipped"]:
        print(f"{state['skipped']} runs were not started: the budget of ${args.budget:.2f} would have been passed")
    print(f"spent on {whose} now: ${spent(args.runs, name, every_routed_model=shared):.4f}")
    return 0


def cmd_build_tasks(args) -> int:
    """Write our build tasks on the DABstep data as Harbor task folders."""
    from .workbench import dabstep_build

    folders = dabstep_build.write_tasks(args.out)
    for folder, task in zip(folders, dabstep_build.TASKS):
        outputs = ", ".join(o.path for o in task.outputs)
        print(f"  {folder.name:<36} {task.level:<7} {outputs}")
    print(f"{len(folders)} tasks written to {args.out}")
    return 0


def cmd_harbor_collect(args) -> int:
    """Join Harbor's verdicts with what our agent recorded, as records under runs/LABEL.

    Harbor jobs for a label go to ``runs/LABEL/harbor/``. Each trial there holds our agent's
    ``record.json`` and trace, and Harbor's reward. The records file is rebuilt on every call.
    """
    import json
    import os
    from datetime import datetime

    from .harness.eval import Cost, Record, RecordStore, RunMeta, Setting, Task, Verdict
    from .harness.trace import read_trace

    runs = Path(args.runs) / args.label
    trials = sorted(p.parent.parent for p in (runs / "harbor").glob("*/*/agent/record.json"))
    if not trials:
        print(f"no trial with a record under {runs / 'harbor'}")
        return 1
    out = runs / "records.jsonl"
    # Written aside and moved into place, so that two calls at once cannot both append.
    # Found when the ADE-bench records came out twice.
    building = runs / f"records.jsonl.{os.getpid()}.part"
    store = RecordStore(building)
    without_verdict = 0
    from .workbench import dabstep_build

    levels = {f"{dabstep_build.ENVIRONMENT}-{t.id}": t.level for t in dabstep_build.TASKS}
    for trial in trials:
        data = json.loads((trial / "agent" / "record.json").read_text(encoding="utf-8"))
        if data.get("built"):  # a builder's trial builds a layer and solves nothing; it is not a result
            continue
        # Harbor shortens a long task name in the trial's folder. Its own config holds the full one.
        config = json.loads((trial / "config.json").read_text(encoding="utf-8"))
        full_name = Path(config.get("task", {}).get("path") or data["task"]["id"]).name
        data["task"]["id"] = full_name
        if full_name in levels:
            data["task"].setdefault("tags", {})["level"] = levels[full_name]
        elif config.get("task", {}).get("path"):  # any other Harbor task states its difficulty in its task.toml
            import tomllib

            toml = Path(config["task"]["path"]) / "task.toml"
            if not toml.is_absolute():
                toml = ROOT / toml
            if toml.exists():
                meta = tomllib.loads(toml.read_text(encoding="utf-8")).get("metadata", {})
                if meta.get("difficulty"):
                    data["task"].setdefault("tags", {})["level"] = str(meta["difficulty"])
        reward_file, checks_file = trial / "verifier" / "reward.txt", trial / "verifier" / "checks.json"
        details: dict = {"final": data.get("final")}
        if data.get("run_error"):  # the agent's run ended in an error; scored, but marked so it can be run again
            details["run_error"] = data["run_error"]
        if checks_file.exists():
            details["checks"] = json.loads(checks_file.read_text(encoding="utf-8"))
        if reward_file.exists() and reward_file.read_text().strip():
            reward = float(reward_file.read_text().strip())
        else:
            reward, without_verdict = 0.0, without_verdict + 1
            details["run_error"] = "Harbor gave no verdict"
        steps = read_trace(trial / "agent" / "trace.jsonl")
        seconds = (datetime.fromisoformat(steps[-1]["ts"]) - datetime.fromisoformat(steps[0]["ts"])).total_seconds()
        cost = data["cost"]
        store.append(Record(
            run_id=trial.name, task=Task.model_validate(data["task"]), setting=Setting.model_validate(data["setting"]),
            verdict=Verdict(passed=reward >= 1.0, score=reward, details=details),
            cost=Cost(seconds=round(seconds, 1), tool_calls=cost.get("tool_calls", 0), model_calls=cost["model_calls"],
                      tokens_in=cost["tokens_in"], tokens_out=cost["tokens_out"], usd=cost["usd"]),
            meta=RunMeta.model_validate(data["meta"]),
            trace_path=str((trial / "agent" / "trace.jsonl").relative_to(runs)),
        ))
    building.replace(out)
    crashed = len(list((runs / "harbor").glob("*/*/agent"))) - len(trials)
    print(f"{len(trials)} trials collected into {out}"
          + (f"; {without_verdict} had no verdict" if without_verdict else "")
          + (f"; {crashed} more trials left no record (the agent failed before finishing)" if crashed > 0 else ""))
    return 0


def _engineer_results(groups: dict, names: list[str], runs: Path) -> dict:
    """The table for build tasks: what was built right, and what the work took."""
    import re

    from .harness.bridge import usage
    from .harness.trace import read_trace

    print(f"{'setting':<24} {'runs':>4} {'pass':>5}  {'easy':>5} {'medium':>6} {'hard':>5}  {'model':>5} {'bash':>5} {'failed':>6} "
          f"{'script':>6} {'manual':>6} {'layer':>5} {'sql from':>8}  {'tokens in':>9} {'secs':>5} {'usd':>7}  stopped")
    print(f"{'':<24} {'':>4} {'':>5}  {'':>5} {'':>6} {'':>5}  {'calls':>5} {'calls':>5} {'cmds':>6} "
          f"{'runs':>6} {'read':>6} {'looks':>5} {'compiler':>8}")
    scores = {}
    for name in names:
        group, n = groups[name], len(groups[name])
        by_level = {}
        for level in ("easy", "medium", "hard"):
            part = [r for r in group if r.task.tags.get("level") == level]
            by_level[level] = f"{sum(bool(r.verdict.passed) for r in part)}/{len(part)}" if part else "-"
        bash = failed = script = manual = looks = handed = stopped = 0
        for r in group:
            steps = read_trace(runs / r.trace_path)
            commands = [s for s in steps if s["kind"] == "tool" and s["name"] == "bash"]
            bash += len(commands)
            failed += sum(1 for s in commands if not re.search(r"\[exit code 0\]\s*$", s.get("result", "")))
            script += sum(1 for s in commands if re.search(r"python3?\s+\S*pipeline\.py", str(s["args"].get("command", ""))))
            manual += any("manual.md" in str(s["args"].get("command", "")) for s in commands)
            u = usage(steps)
            looks += u["described"] + u["compiled_queries"] + u["compiled_sql"]
            handed += u["compiled_sql"]
            stopped += any(s.get("kind") == "note" and s.get("name") == "limit" for s in steps)
        passed = sum(bool(r.verdict.passed) for r in group)
        print(f"{name:<24} {n:>4} {passed:>5}  {by_level['easy']:>5} {by_level['medium']:>6} {by_level['hard']:>5}  "
              f"{sum(r.cost.model_calls for r in group) / n:>5.1f} {bash / n:>5.1f} {failed / n:>6.1f} {script / n:>6.1f} "
              f"{manual:>4}/{n:<1} {looks / n:>5.1f} {handed / n:>8.1f}  {sum(r.cost.tokens_in for r in group) / n:>9.0f} "
              f"{sum(r.cost.seconds for r in group) / n:>5.0f} {sum(r.cost.usd for r in group):>7.4f}  {stopped}")
        scores[name] = {r.task.id: float(bool(r.verdict.passed)) for r in group}
    return scores


def cmd_rejudge(args) -> int:
    """Judge recorded runs again from their traces, after a fix to how a final reply is read.

    No model is called. The records as run are left untouched; the new verdicts go to
    ``records.rejudged.jsonl`` beside them, each with the answer and the verdict as run.
    """
    from .harness.adapters import DabstepAdapter
    from .harness.eval import RecordStore
    from .harness.inquire import extract_answer
    from .harness.trace import read_trace

    runs = Path(args.runs) / args.label
    records = RecordStore(runs / "records.jsonl").load()
    if not records:
        print(f"no records in {runs}")
        return 1
    adapter = DabstepAdapter(args.db)
    out = runs / "records.rejudged.jsonl"
    if out.exists():
        out.unlink()
    store = RecordStore(out)
    changed_answers = flipped = 0
    for record in records:
        ends = [s for s in read_trace(runs / record.trace_path) if s["kind"] == "node" and s.get("event") == "end"]
        as_run = record.verdict.details.get("answer")
        final = ends[-1].get("final", "") if ends else ""
        cut = final.endswith("more characters]")  # an older trace kept only the start of a long reply
        answer = as_run if (cut or not ends) else extract_answer(final)
        verdict = adapter.judge(record.task, answer)
        verdict.details.update({"rejudged": True, "answer_as_run": as_run, "passed_as_run": record.verdict.passed})
        if "run_error" in record.verdict.details:
            verdict.details["run_error"] = record.verdict.details["run_error"]
        changed_answers += answer != as_run
        flipped += verdict.passed != record.verdict.passed
        store.append(record.model_copy(update={"verdict": verdict}))
    print(f"{len(records)} runs judged again from their traces: {changed_answers} answers read differently, "
          f"{flipped} verdicts changed")
    print(f"written to {out}; the records as run are unchanged")
    return 0


def cmd_official(args) -> int:
    """Set our verdicts beside the benchmark's own, wherever a public submission gave the same answer."""
    from collections import defaultdict

    from .harness.adapters import DabstepAdapter
    from .harness.eval import RecordStore, latest, paired_bootstrap

    adapter = DabstepAdapter(args.db)
    if not adapter._official_table():
        print("no table of official verdicts; see the top of adapters/dabstep.py")
        return 1
    groups = defaultdict(list)
    for label in args.labels:
        runs = Path(args.runs) / label
        rejudged = runs / "records.rejudged.jsonl"
        for r in latest(RecordStore(rejudged if rejudged.exists() else runs / "records.jsonl").load()):
            if not r.task.id.startswith("dabstep-dev-") and not r.setting.name.endswith("/deep"):
                groups[r.setting.name].append(r)
    print(f"{'setting':<36} {'runs':>5} {'ours':>6} | {'official verdict known':>22} {'right':>6} {'wrong':>6} | "
          f"{'ours right, official wrong':>27} {'ours wrong, official right':>27} | {'official where known':>21}")
    combined = {}
    names = sorted(groups, key=lambda n: (n.split("/", 1)[-1], len(groups[n][0].setting.brain_use)))
    for name in names:
        g = groups[name]
        verdicts = [(bool(r.verdict.passed), adapter.official(r.task, r.verdict.details.get("answer"))) for r in g]
        known = [(o, v) for o, v in verdicts if v is not None]
        both = {r.task.id: float(v if v is not None else o) for r, (o, v) in zip(g, verdicts)}
        combined[name] = both
        print(f"{name:<36} {len(g):>5} {sum(o for o, _ in verdicts):>6} | {len(known):>22} {sum(v for _, v in known):>6} "
              f"{sum(not v for _, v in known):>6} | {sum(o and not v for o, v in known):>27} {sum(v and not o for o, v in known):>27} | "
              f"{int(sum(both.values())):>13} of {len(g):<4}")
    print("\nOfficial where known: the benchmark's verdict where a public submission gave the same answer, and ours for the rest.")
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.split("/", 1)[-1] != b.split("/", 1)[-1] or not set(combined[a]) & set(combined[b]):
                continue
            mean, low, high = paired_bootstrap(combined[a], combined[b])
            print(f"  {b}  minus  {a}: {mean:+.2f}  [{low:+.2f}, {high:+.2f}]  on {len(set(combined[a]) & set(combined[b]))} questions")
    return 0


def cmd_learn(args) -> int:
    """The learning experiment on DABstep: plan it, learn on its batches, or score a layer on its
    evaluation set. Learning and scoring cost money."""
    import json

    from .harness.adapters import DabstepAdapter
    from .harness.learn import evaluate, plan, train
    from .models import make_model, price_of

    load_env()
    adapter = DabstepAdapter(args.db)
    out = Path(args.runs) / args.label
    out.mkdir(parents=True, exist_ok=True)
    if args.stage == "plan":
        if (out / "plan.json").exists():
            print(f"not drawn: {out / 'plan.json'} exists, and a plan is drawn once")
            return 1
        drawn = plan(adapter, args.seed, args.batches, args.batch_size)
        drawn["start_layer"] = args.start
        (out / "plan.json").write_text(json.dumps(drawn, indent=1))
        print(f"plan: {len(drawn['learning'])} learning batches of {args.batch_size}, "
              f"{len(drawn['evaluation'])} questions to evaluate on, seed {args.seed}; written to {out / 'plan.json'}")
        return 0
    prices = price_of(args.model_name)
    if prices is None:
        print(f"not ready: no price known for {args.model_name}")
        return 1
    model = make_model(args.model_name, timeout=120, max_retries=2)
    start = Path(json.loads((out / "plan.json").read_text())["start_layer"])
    if args.stage == "train":
        improver_prices = price_of(args.improver)
        if improver_prices is None:
            print(f"not ready: no price known for {args.improver}")
            return 1
        train(adapter, Path(args.db), out, start, model, args.model_name, prices, make_model(args.improver, timeout=180,
              max_retries=2), improver_prices, args.workers, args.budget, args.max_usd_per_task, Path(args.runs))
        return 0
    layer = Path(args.layer_file) if args.layer_file else out / "layers" / f"round-{args.round}.yaml"
    result = evaluate(adapter, out, layer, args.name or f"round-{args.round}", model, args.model_name, prices,
                      args.workers, args.budget, args.max_usd_per_task, Path(args.runs))
    print(f"{result['name']}: {result['right']} of {result['answered']} right on the evaluation set (${result['usd']:.3f})")
    return 0


def cmd_curve(args) -> int:
    """The learning experiment: every layer version on the same evaluation set, against the start."""
    import json

    from .harness.adapters import DabstepAdapter
    from .harness.eval import RecordStore, latest, paired_bootstrap
    from .harness.learn import verdict

    adapter = DabstepAdapter(args.db)
    root = Path(args.runs) / args.label
    if (root / "train.json").exists():
        print("learning batches (each scored before the improver read it):")
        for r in json.loads((root / "train.json").read_text()):
            print(f"  batch {r['batch']}: {r['right']}/{r['answered']} right; then {r['admitted']} edits admitted, "
                  f"{r['refused']} refused")
    runs = sorted(p.name.removeprefix("eval-") for p in root.glob("eval-*") if (p / "records.jsonl").exists())
    scores = {n: {r.task.id: float(verdict(adapter, r)) for r in latest(RecordStore(root / f"eval-{n}" / "records.jsonl").load())}
              for n in runs}
    base = "round-0" if "round-0" in scores else None
    print(f"\nevaluation set ({len(json.loads((root / 'plan.json').read_text())['evaluation'])} questions, never read by the improver):")
    for n in runs:
        s = scores[n]
        line = f"  {n:<16} {int(sum(s.values()))}/{len(s)}  {100 * sum(s.values()) / max(len(s), 1):5.1f}%"
        if base and n != base and set(s) & set(scores[base]):
            mean, low, high = paired_bootstrap(scores[base], s)
            line += f"   minus round-0: {100 * mean:+5.1f} points [{100 * low:+5.1f}, {100 * high:+5.1f}]"
        print(line)
    return 0


def cmd_lake_build(args) -> int:
    """A data lake's layer: code discovery always, then our agents when --agents is given (MADS stages 0 to 4).

    The lake is read in place; for the agents it is copied into one DuckDB file with the same reader, so the
    layer's datasets and the files match. Built once per lake, never from a task."""
    import json

    import yaml

    from .harness.discover.lake import lake_layer, open_lake

    lake, out = Path(args.lake), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    name = args.name or lake.name
    doc = lake_layer(lake, name, mount=args.mount)
    (out / "code.yaml").write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"code: {len(doc.get('datasets', []))} datasets -> {out / 'code.yaml'}")
    if not args.agents:
        return 0
    from .harness.budget import spent
    from .harness.discover.builder import build
    from .models import make_model, price_of

    model_name = args.model_name or "gpt-6-luna"
    prices = price_of(model_name)
    if prices is None:
        print(f"no price known for {model_name}")
        return 1
    if spent(Path(args.runs), model_name) + 1.0 > args.budget:
        print(f"stopped: budget ${args.budget:.2f} for {model_name}")
        return 1
    db = out / f"{name}.duckdb"
    if not db.exists():  # the lake as tables, read exactly as the layer reads it
        con, views, _ = open_lake(lake)
        con.execute(f"attach '{db}' as lakedb")
        for view in views:
            con.execute(f'create table lakedb."{view}" as select * from "{view}"')
        con.close()
    _, views, _ = open_lake(lake)
    trace = Path(args.runs) / f"lake-build-{name}"
    record = build(lake, db, out, make_model(model_name, timeout=120, max_retries=2), prices[0], prices[1],
                   trace_dir=trace, programs=True, name="built", slice_size=args.slice, agent_usd=args.agent_usd)
    (trace / "record.json").write_text(json.dumps({"setting": {"models": {"build": model_name}},
                                                   "cost": {"usd": record["usd"]}}) + "\n")
    built = yaml.safe_load((out / "built.yaml").read_text(encoding="utf-8"))
    for ds in built.get("datasets", []):  # so the agent can go from a dataset to its file
        path = views.get(ds["name"])
        if path is not None and f"{args.mount}/" not in (ds.get("description") or ""):
            ds["description"] = f"File {args.mount}/{path.relative_to(lake).as_posix()}. " + (ds.get("description") or "")
    (out / "built.yaml").write_text(yaml.safe_dump(built, sort_keys=False, allow_unicode=True), encoding="utf-8")
    db.unlink(missing_ok=True)  # a copy of the data; the lake stays the source
    print(f"agents: {len(record['parts'])} parts proposed, {record['refuted']} refuted, {record['kept']} kept; "
          f"${record['usd']:.3f} -> {out / 'built.yaml'}")
    return 0


def cmd_ade_build(args) -> int:
    """Build ADE-bench layers with agents, once per project, from the project as shipped (alpha A17)."""
    import json

    from .harness.budget import spent
    from .harness.discover.builder import build
    from .models import make_model, price_of

    load_env()
    from .config import model_for

    args.model_name = args.model_name or model_for("build") or "gpt-6-luna"  # the build role in .env, if no name is given
    prices = price_of(args.model_name)
    if prices is None:
        print(f"no price known for {args.model_name}")
        return 1
    model = make_model(args.model_name, timeout=120, max_retries=2)
    print(f"building with {args.model_name}")
    tasks_root = Path(args.tasks)
    projects = {}
    for task in sorted(tasks_root.glob("*/environment")):
        db = (task / "db_name.txt").read_text().strip()
        projects.setdefault(db, task / "project")
    if args.built:  # the estates with every dbt model built, and their projects, from data/ade-bench/built/
        projects = {db: Path(args.data) / "built" / f"{db}-project" for db in projects}
    for db, root in sorted(projects.items()):
        if args.only and db not in args.only.split(","):
            continue
        already = spent(Path(args.runs), args.model_name)
        if already + 1.0 > args.budget:
            print(f"stopped: ${already:.2f} spent on {args.model_name}, budget ${args.budget:.2f}")
            return 1
        out = ROOT / "brains" / "ade" / db
        label = f"ade-build-{args.name}" if args.name else ("ade-build-programmatic" if args.programs else "ade-build")
        database = Path(args.data) / "built" / f"{db}.duckdb" if args.built else Path(args.data) / f"{db}.duckdb"
        record = build(root, database, out, model, prices[0], prices[1], trace_dir=Path(args.runs) / label / db,
                       programs=args.programs, name=args.name or None, slice_size=args.slice, agent_usd=args.agent_usd)
        # the build's cost goes in the ledger, as every paid run does
        ledger = Path(args.runs) / label / db / "record.json"
        ledger.write_text(json.dumps({"setting": {"models": {"build": args.model_name}},
                                      "cost": {"usd": record["usd"]}}) + "\n")
        print(f"{db}: {record['datasets']} datasets; {len(record['parts'])} parts proposed, {record['refuted']} refuted, "
              f"{record['kept']} kept; ${record['usd']:.3f}")
    return 0


def cmd_layers(args) -> int:
    """Every layer version runs used, and whether its file can still be found."""
    from .harness.layers import layer_files, versions_used

    files = layer_files(ROOT)
    used = versions_used(Path(args.runs))
    missing = 0
    for version, n in used.most_common():
        paths = files.get(version, [])
        missing += not paths
        where = str(paths[0].relative_to(ROOT)) + (f" (and {len(paths) - 1} copies)" if len(paths) > 1 else "") if paths else "NOT FOUND"
        print(f"{version}  {n:>5} runs  {where}")
    print(f"{len(used)} versions used by {sum(used.values())} runs; {missing} not found")
    return 1 if missing else 0


def cmd_ade_learn(args) -> int:
    """Improve each project's agent-built ADE layer from the learning tasks' traces (alpha A17, stage 8)."""
    import json

    from .harness.learn.ade import digest, improve_project, learning_trials, project_facts, project_of
    from .models import make_model, price_of

    load_env()
    prices = price_of(args.model_name)
    model = make_model(args.model_name, timeout=120, max_retries=2)
    tasks_root = Path(args.tasks)
    split = json.loads((ROOT / "tasks" / "ade-splits.json").read_text())
    trials = {}
    for job in args.job.split(","):  # a later job's trial of a task replaces an earlier one
        trials.update(learning_trials(Path(args.runs) / args.label / "harbor" / job, split["learning"]))
    by_project: dict[str, list[str]] = {}
    for task, trial in trials.items():
        by_project.setdefault(project_of(tasks_root, task), []).append(
            digest(trial, (tasks_root / task / "instruction.md").read_text(encoding="utf-8")))
    for db, digests in sorted(by_project.items()):
        root = next(p.parent / "project" for p in tasks_root.glob("*/environment/db_name.txt") if p.read_text().strip() == db)
        out = ROOT / "brains" / "ade" / db
        record = improve_project(model, out / "semantic_model.yaml", Path(args.data) / f"{db}.duckdb", project_facts(root),
                                 digests, out, Path(args.runs) / "ade-learn" / db, prices[0], prices[1])
        (Path(args.runs) / "ade-learn" / db / "record.json").write_text(
            json.dumps({"setting": {"models": {"learn": args.model_name}}, "cost": {"usd": record["usd"]}}) + "\n")
        print(f"{db}: {record['tasks']} learning tasks; {len(record['parts'])} parts, {record['refuted']} refuted, "
              f"{record['kept']} kept; ${record['usd']:.3f}")
    return 0

def cmd_results(args) -> int:
    """Compare the settings recorded under one label: pass rate, cost, and how the layer was used."""
    from collections import defaultdict

    from .harness.bridge import usage
    from .harness.eval import RecordStore, changed, paired_bootstrap
    from .harness.trace import read_trace

    runs = Path(args.runs) / args.label
    from .harness.eval import latest

    name = "records.rejudged.jsonl" if args.rejudged else "records.jsonl"
    records = latest(RecordStore(runs / name).load())
    if not records:
        print(f"no {name} in {runs}")
        return 1
    groups = defaultdict(list)
    for r in records:
        groups[r.setting.name].append(r)
    print(f"{runs / name}   {len(records)} runs   split(s): {', '.join(sorted({r.task.split for r in records}))}\n")
    names = sorted(groups, key=lambda name: (len(groups[name][0].setting.brain_use), name))
    building = all(r.task.operation == "engineer" for r in records)
    scores = _engineer_results(groups, names, runs) if building else {}
    if not building:
        print(f"{'setting':<28} {'runs':>4} {'pass':>5} {'rate':>6}  {'easy':>7} {'hard':>7}  {'calls':>5} {'tokens in':>9} {'usd':>8}  "
              f"{'read 1st':>8} {'compiled':>8} {'refused':>7} {'raw sql':>7} {'on layer':>8}  stopped")
    for name in ([] if building else names):
        group = groups[name]
        passed = sum(bool(r.verdict.passed) for r in group)
        by_level = {}
        for level in ("easy", "hard"):
            part = [r for r in group if r.task.tags.get("level") == level]
            by_level[level] = f"{sum(bool(r.verdict.passed) for r in part)}/{len(part)}" if part else "-"
        used = defaultdict(int)
        stopped = 0
        for r in group:
            steps = read_trace(runs / r.trace_path)
            u = usage(steps)
            for key in ("compiled_queries", "compiled_refused", "raw_sql", "raw_sql_on_layer"):
                used[key] += u.get(key, 0)
            tools = [s for s in steps if s.get("kind") == "tool"]
            used["read_first"] += bool(tools) and tools[0]["name"] == "semantic_describe"
            stopped += any(s.get("kind") == "note" and s.get("name") == "limit" for s in steps)
        n = len(group)
        print(f"{name:<28} {n:>4} {passed:>5} {passed / n:>6.0%}  {by_level['easy']:>7} {by_level['hard']:>7}  "
              f"{sum(r.cost.model_calls for r in group) / n:>5.1f} {sum(r.cost.tokens_in for r in group) / n:>9.0f} "
              f"{sum(r.cost.usd for r in group):>8.4f}  {used['read_first']:>8} {used['compiled_queries']:>8} {used['compiled_refused']:>7} "
              f"{used['raw_sql']:>7} {used['raw_sql_on_layer']:>8}  {stopped}")
        per_task = defaultdict(list)
        for r in group:
            per_task[r.task.id].append(float(bool(r.verdict.passed)))
        scores[name] = {task: sum(v) / len(v) for task, v in per_task.items()}

    if len(names) > 1:
        print("\nPairs, on the tasks both have (difference in pass rate, with a 95% interval from resampling tasks)")
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            shared = set(scores[a]) & set(scores[b])
            if not shared:
                continue
            mean, low, high = paired_bootstrap(scores[a], scores[b])
            differs = changed(groups[a][0].setting, groups[b][0].setting)
            print(f"  {b}  minus  {a}: {mean:+.2f}  [{low:+.2f}, {high:+.2f}]  on {len(shared)} tasks   differs in: {', '.join(differs)}")
    return 0


def cmd_trace(args) -> int:
    """Summarize one trace and list what the detectors found in it."""
    import json

    from .harness.trace import read_trace, summarize

    steps = read_trace(args.path)
    print(json.dumps(summarize(steps), indent=2))
    _print_findings(steps)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bh", description="Brain harness")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="report what is ready and what is missing").set_defaults(fn=cmd_doctor)

    shop = sub.add_parser("mini-shop", help="build the synthetic mini-shop database")
    shop.add_argument("path", nargs="?", default=str(ROOT / "workbench" / "out" / "mini_shop.duckdb"))
    shop.add_argument("--seed", type=int, default=0)
    shop.set_defaults(fn=cmd_mini_shop)

    check = sub.add_parser("model-check", help="one tiny model call to confirm a key works")
    check.add_argument("--role", default="reason", choices=sorted(ROLE_VARS))
    check.set_defaults(fn=cmd_model_check)

    recover = sub.add_parser("recover", help="mechanical Discover baseline on the mini-shop, scored")
    recover.add_argument("--seed", type=int, default=0)
    recover.add_argument("--runs", default=str(ROOT / "runs"))
    recover.set_defaults(fn=cmd_recover)

    discover = sub.add_parser("discover", help="the Discover agent on the mini-shop, with a real model")
    discover.add_argument("--seed", type=int, default=0)
    discover.add_argument("--role", default="reason", choices=sorted(ROLE_VARS))
    discover.add_argument("--runs", default=str(ROOT / "runs"))
    discover.add_argument("--max-model-calls", type=int, default=40)
    discover.add_argument("--max-tool-calls", type=int, default=80)
    discover.add_argument("--max-seconds", type=float, default=900.0)
    discover.add_argument("--max-usd", type=float, default=None, help="needs --price-in and --price-out")
    discover.add_argument("--price-in", type=float, default=None, help="dollars per million input tokens")
    discover.add_argument("--price-out", type=float, default=None, help="dollars per million output tokens")
    discover.set_defaults(fn=cmd_discover)

    dab = sub.add_parser("dabstep", help="build the DABstep database from its context files")
    dab.add_argument("--context", default=str(ROOT / "data" / "dabstep" / "context"))
    dab.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    dab.set_defaults(fn=cmd_dabstep)

    split = sub.add_parser("dabstep-split", help="draw DABstep's test set from the held-out questions, once")
    split.add_argument("--easy", type=int, required=True)
    split.add_argument("--hard", type=int, required=True)
    split.add_argument("--seed", type=int, required=True)
    split.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    split.set_defaults(fn=cmd_dabstep_split)

    est = sub.add_parser("estate", help="discovery on a large estate with no model: inventory, lineage, keys, joins, a draft layer")
    est.add_argument("--db", default=str(ROOT / "data" / "data-eng-bench" / "retail.duckdb"))
    est.add_argument("--exclude-schemas", default="main", help="schemas left out of keys and joins: for dbt, its models")
    est.add_argument("--name", default="retail_estate_draft")
    est.add_argument("--out", default=str(ROOT / "runs" / "estate" / "draft.yaml"))
    est.set_defaults(fn=cmd_estate)

    semantic = sub.add_parser("semantic", help="show a semantic model, or check it against the data")
    semantic.add_argument("action", choices=["show", "check"])
    semantic.add_argument("model", help="an Apache Ossie semantic model, in YAML")
    semantic.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    semantic.set_defaults(fn=cmd_semantic)

    dbt_emit = sub.add_parser("dbt-emit", help="write an Ossie layer as dbt semantic models and metrics for a dbt project")
    dbt_emit.add_argument("layer", help="an Apache Ossie semantic model, in YAML")
    dbt_emit.add_argument("project", help="the dbt project; only its model file names are read")
    dbt_emit.add_argument("out", help="the folder to write into, such as PROJECT/models/semantic")
    dbt_emit.add_argument("--extras", help="YAML with what our builder would add: agg_time_dimension, measures, non_additive")
    dbt_emit.add_argument("--row-counts", action="store_true", help="give every semantic model with a time dimension a <model>_rows count metric")
    dbt_emit.set_defaults(fn=cmd_dbt_emit)

    lc = sub.add_parser("layer-check", help="rule 23 on a layer file: loads with Ossie, passes Apache's validator, "
                                            "converts to MetricFlow and dbt accepts it")
    lc.add_argument("layer", help="an Apache Ossie semantic model, in YAML")
    target = lc.add_mutually_exclusive_group()
    target.add_argument("--project", help="a dbt project to convert into; it is copied first, never written")
    target.add_argument("--lake", help="a folder of CSV or Parquet files; a dbt project with one model per file is generated")
    lc.add_argument("--json", help="also write the full result as JSON to this file")
    lc.set_defaults(fn=cmd_layer_check)

    inquire = sub.add_parser("inquire", help="answer DABstep questions with a model and a way of using the semantic layer")
    inquire.add_argument("--layer", required=True, choices=["none", "read", "compiled"])
    inquire.add_argument("--graph", default="floor", choices=["floor", "deep"],
                         help="floor: the plain tool loop. deep: Deep Agents, with planning, files and a subagent")
    inquire.add_argument("--label", required=True, help="a name for this set of runs; they go to runs/LABEL/")
    inquire.add_argument("--split", default="development", choices=["development", "test", "held-out"],
                         help="test is the frozen draw in tasks/dabstep-splits.json. held-out is every other question "
                              "outside development; running it is a logged decision")
    inquire.add_argument("--level", choices=["easy", "hard"])
    inquire.add_argument("--ids", help="task ids, separated by commas")
    inquire.add_argument("--limit", type=int, help="the first N tasks only")
    inquire.add_argument("--attempts", type=int, default=1)
    inquire.add_argument("--workers", type=int, default=4)
    inquire.add_argument("--role", default="reason", choices=sorted(ROLE_VARS))
    inquire.add_argument("--model-name", help="a model by name, in place of the role's; a name with a slash goes to OpenRouter")
    inquire.add_argument("--model", default=str(ROOT / "brains" / "dabstep" / "semantic_model.yaml"),
                         help="the semantic model, in YAML")
    inquire.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    inquire.add_argument("--runs", default=str(ROOT / "runs"))
    inquire.add_argument("--budget", type=float, default=5.0, help="dollars this model may cost across all runs")
    inquire.add_argument("--max-usd-per-task", type=float, default=0.10)
    inquire.add_argument("--max-model-calls", type=int, default=30)
    inquire.add_argument("--max-tool-calls", type=int, default=40)
    inquire.add_argument("--max-seconds", type=float, default=600.0)
    inquire.add_argument("--price-in", type=float, default=None, help="dollars per million input tokens")
    inquire.add_argument("--price-out", type=float, default=None, help="dollars per million output tokens")
    inquire.set_defaults(fn=cmd_inquire)

    results = sub.add_parser("results", help="compare the settings recorded under one label")
    results.add_argument("label")
    results.add_argument("--runs", default=str(ROOT / "runs"))
    results.add_argument("--rejudged", action="store_true", help="read the verdicts written by `bh rejudge`")
    results.set_defaults(fn=cmd_results)

    build_tasks = sub.add_parser("build-tasks", help="write our build tasks on the DABstep data as Harbor task folders")
    build_tasks.add_argument("--out", default=str(ROOT / "workbench" / "out" / "dabstep-build"))
    build_tasks.set_defaults(fn=cmd_build_tasks)

    collect = sub.add_parser("harbor-collect", help="join Harbor's verdicts with our agent's records, under runs/LABEL")
    collect.add_argument("label")
    collect.add_argument("--runs", default=str(ROOT / "runs"))
    collect.set_defaults(fn=cmd_harbor_collect)

    official = sub.add_parser("official", help="our verdicts beside the benchmark's own, from its public scored submissions")
    official.add_argument("labels", nargs="+", help="one or more run labels; their runs are pooled by setting")
    official.add_argument("--runs", default=str(ROOT / "runs"))
    official.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    official.set_defaults(fn=cmd_official)

    lrn = sub.add_parser("learn", help="the learning experiment on DABstep: plan, train, or evaluate a layer")
    lrn.add_argument("stage", choices=["plan", "train", "evaluate"])
    lrn.add_argument("--label", required=True)
    lrn.add_argument("--batches", type=int, default=3)
    lrn.add_argument("--batch-size", type=int, default=30)
    lrn.add_argument("--seed", type=int, default=20261209)
    lrn.add_argument("--start", default=str(ROOT / "brains" / "dabstep" / "versions" / "semantic_model.v0.yaml"))
    lrn.add_argument("--round", type=int, default=0, help="for evaluate: which layer version")
    lrn.add_argument("--name", help="for evaluate: a name for the run, such as round-0-again")
    lrn.add_argument("--layer-file", help="for evaluate: a layer file outside the rounds, such as a reference")
    lrn.add_argument("--model-name", default="gpt-6-luna")
    lrn.add_argument("--improver", default="gpt-6-luna")
    lrn.add_argument("--workers", type=int, default=6)
    lrn.add_argument("--budget", type=float, default=35.0)
    lrn.add_argument("--max-usd-per-task", type=float, default=0.10)
    lrn.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    lrn.add_argument("--runs", default=str(ROOT / "runs"))
    lrn.set_defaults(fn=cmd_learn)

    crv = sub.add_parser("curve", help="the learning experiment's curves, arm beside arm")
    crv.add_argument("label")
    crv.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    crv.add_argument("--runs", default=str(ROOT / "runs"))
    crv.set_defaults(fn=cmd_curve)

    al = sub.add_parser("ade-learn", help="improve the agent-built ADE layers from learning tasks' traces; costs money")
    al.add_argument("--label", default="ade-v1")
    al.add_argument("--job", default="built-a1", help="the Harbor jobs whose learning-task trials are read, comma separated")
    al.add_argument("--tasks", default=str(ROOT / "external" / "harbor" / "ade-bench"))
    al.add_argument("--data", default=str(ROOT / "data" / "ade-bench"))
    al.add_argument("--model-name", default="gpt-6-luna")
    al.add_argument("--runs", default=str(ROOT / "runs"))
    al.set_defaults(fn=cmd_ade_learn)

    lay = sub.add_parser("layers", help="every layer version runs used, and whether its file can still be found")
    lay.add_argument("--runs", default=str(ROOT / "runs"))
    lay.set_defaults(fn=cmd_layers)

    ab = sub.add_parser("ade-build", help="build ADE-bench layers with agents, once per project (alpha A17); costs money")
    ab.add_argument("--tasks", default=str(ROOT / "external" / "harbor" / "ade-bench"),
                    help="Harbor's ADE-bench tasks; only each task's environment/project and db_name.txt are read")
    ab.add_argument("--data", default=str(ROOT / "data" / "ade-bench"), help="the projects' DuckDB files")
    ab.add_argument("--model-name", default="", help="the builder's model; default: MODEL_BUILD in .env, else gpt-6-luna")
    ab.add_argument("--budget", type=float, default=40.0)
    ab.add_argument("--only", default="", help="databases to build, comma separated")
    ab.add_argument("--programs", action="store_true", help="give the agents a Python sandbox (programmatic discovery)")
    ab.add_argument("--built", action="store_true", help="build from the estates with every dbt model built (data/ade-bench/built)")
    ab.add_argument("--name", default="", help="name the layer and its record, such as org-sol")
    ab.add_argument("--slice", type=int, default=25, help="datasets an agent works on at once")
    ab.add_argument("--agent-usd", type=float, default=None, help="dollar limit for each agent")
    ab.add_argument("--runs", default=str(ROOT / "runs"))
    ab.set_defaults(fn=cmd_ade_build)

    lb = sub.add_parser("lake-build", help="a data lake's layer: code discovery, then agents with --agents (costs money)")
    lb.add_argument("lake", help="the folder of files, e.g. data/kramabench/legal")
    lb.add_argument("out", help="where the layers go, e.g. brains/kramabench/legal")
    lb.add_argument("--name", default="", help="the layer's name; default: the folder's name")
    lb.add_argument("--mount", default="/app/data", help="where the agent will find the files")
    lb.add_argument("--agents", action="store_true", help="add the multi-agent build after the code layer")
    lb.add_argument("--model-name", default="", help="the builder's model; default gpt-6-luna")
    lb.add_argument("--budget", type=float, default=55.0)
    lb.add_argument("--slice", type=int, default=40, help="datasets an agent works on at once")
    lb.add_argument("--agent-usd", type=float, default=0.39, help="dollar limit for each agent")
    lb.add_argument("--runs", default=str(ROOT / "runs"))
    lb.set_defaults(fn=cmd_lake_build)

    rejudge = sub.add_parser("rejudge", help="judge recorded runs again from their traces; calls no model")
    rejudge.add_argument("label")
    rejudge.add_argument("--runs", default=str(ROOT / "runs"))
    rejudge.add_argument("--db", default=str(ROOT / "data" / "dabstep" / "dabstep.duckdb"))
    rejudge.set_defaults(fn=cmd_rejudge)

    trace = sub.add_parser("trace", help="summarize one trace.jsonl and list findings")
    trace.add_argument("path")
    trace.set_defaults(fn=cmd_trace)

    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
