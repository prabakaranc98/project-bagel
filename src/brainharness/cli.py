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

    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
