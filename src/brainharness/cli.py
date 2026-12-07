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
from .config import KEY_NAMES, ROLE_VARS, ROOT, ConfigError, key_status, load_env, model_for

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
        model = get_model(args.role, max_tokens=8)
    except ConfigError as exc:
        print(f"not ready: {exc}")
        return 1
    name = model_for(args.role)
    started = time.time()
    reply = model.invoke("Reply with the single word: ready")
    print(f"{args.role}: {name} via {provider_for(name)} answered in {time.time() - started:.1f}s")
    print(f"reply: {reply.text.strip()[:40]!r}")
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

    trace = sub.add_parser("trace", help="summarize one trace.jsonl and list findings")
    trace.add_argument("path")
    trace.set_defaults(fn=cmd_trace)

    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
