"""Engineer: build tasks, their check, and the agent with a shell. No network, no container."""

import json
import subprocess

import pytest

from brainharness.brain.semantic import load_model
from brainharness.harness.bridge import usage
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.harness.engineer import EngineerAgent
from brainharness.harness.eval import Task, changed
from brainharness.harness.kit import ScriptedChatModel, call, make_bash_tool, say
from brainharness.harness.trace import TraceRecorder, read_trace
from brainharness.workbench import dabstep_build, mini_shop
from brainharness.workbench.build_check import compare, run

from test_bridge import MODEL


def test_the_comparison_names_what_is_wrong():
    expected = [{"merchant": "A", "month": 1, "volume": 10.5, "top": "x"}, {"merchant": "A", "month": 2, "volume": 3.0, "top": "y"}]
    keys, values = ["merchant", "month"], ["volume", "top"]
    # a CSV gives text back: 1.0 for 1, and numbers as strings
    same = [{"merchant": "A", "month": "2.0", "volume": "3", "top": "y"}, {"merchant": " A ", "month": "01", "volume": "10.5000001", "top": "x"}]
    assert compare(expected, same, keys, values) == []
    assert compare(expected, [{"merchant": "A", "month": "1", "volume": "10.5"}], keys, values) == ["missing columns: top"]
    wrong = [dict(same[0], volume="4"), same[1], {"merchant": "B", "month": "1", "volume": "1", "top": "z"}]
    problems = compare(expected, wrong, keys, values)
    assert problems[0].startswith("1 rows should not be there") and problems[1].startswith("volume is wrong in 1 of 2 rows")
    assert compare(expected, same[:1], keys, values)[0].startswith("1 expected rows are missing")
    assert compare(expected, [same[0], same[0]], keys, values)[0].startswith("more than one row")


def test_every_task_is_written_as_a_harbor_task_that_hides_its_reference(tmp_path):
    folders = dabstep_build.write_tasks(tmp_path)
    assert [f.name for f in folders] == [f"dabstep-build-{t.id}" for t in dabstep_build.TASKS]
    for folder, task in zip(folders, dabstep_build.TASKS):
        for name in ("instruction.md", "task.toml", "environment/Dockerfile", "tests/test.sh", "tests/check.py",
                     "tests/spec.json", "solution/solve.sh"):
            assert (folder / name).exists(), name
        text = (folder / "instruction.md").read_text()
        # found in a first trace: 30 merchants exist and 5 have payments, and "one row per merchant" did not say which
        assert "Write a row only where there is at least one payment." in text
        spec = json.loads((folder / "tests" / "spec.json").read_text())
        for output, written in zip(task.outputs, spec["outputs"]):
            assert f"/app/{output.path}" in text and all(c in text for c in output.keys + output.values)
            assert written["reference"] == output.reference
            # the agent is told what to build, never how the reference computes it
            assert output.reference not in text
    # found in a first container build: quotes in the build script met the shell. It now travels encoded.
    import ast
    import base64
    import re
    image = (folders[0] / "environment" / "Dockerfile").read_text()
    encoded = re.search(r"RUN echo (\S+) \| base64 -d", image).group(1)
    ast.parse(base64.b64decode(encoded).decode())
    assert base64.b64decode(encoded).decode() == dabstep_build.build_script()


def test_the_check_runs_a_script_from_a_clean_state(tmp_path):
    shop = mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=50)
    app = tmp_path / "app"
    (app / "out").mkdir(parents=True)
    (app / "out" / "stale.csv").write_text("left over from an earlier run")
    spec = {"script": "pipeline.py", "outputs": [{
        "path": "out/by_status.csv", "keys": ["status_code"], "values": ["orders"],
        "reference": "select status_code, count(*) as orders from sales.orders group by 1"}]}
    good = (f"import duckdb, os\nos.makedirs('out', exist_ok=True)\n"
            f"duckdb.connect({str(shop)!r}, read_only=True).execute(\"copy (select status_code, count(*) as orders "
            f"from sales.orders group by 1) to 'out/by_status.csv' (header)\")\n")
    (app / "pipeline.py").write_text(good)
    assert all(c["passed"] for c in run(spec, app, shop)) and not (app / "out" / "stale.csv").exists()

    (app / "pipeline.py").write_text(good.replace("count(*) as orders", "count(*) + 1 as orders"))
    assert [c["passed"] for c in run(spec, app, shop)] == [True, True, True, False]
    (app / "pipeline.py").write_text("raise SystemExit('boom')")
    checks = run(spec, app, shop)
    assert [c["passed"] for c in checks] == [True, False] and "boom" in checks[1]["detail"]
    (app / "pipeline.py").unlink()
    assert [c["passed"] for c in run(spec, app, shop)] == [False]


def test_a_chart_is_checked_for_its_form_and_for_the_data_inside_it(tmp_path):
    from brainharness.workbench.build_check import chart_problems

    asked = {"mark": "line", "encoding": {"x": "month", "y": "fraud_rate", "color": "merchant"}}
    good = {"mark": {"type": "line", "point": True}, "data": {"values": [{"merchant": "A", "month": 1, "fraud_rate": 0.1}]},
            "encoding": {"x": {"field": "month", "type": "ordinal"}, "y": {"field": "fraud_rate"}, "color": {"field": "merchant"}}}
    assert chart_problems(good, asked) == []
    bad = {"mark": "bar", "data": {"url": "data.csv"}, "encoding": {"x": {"field": "month"}, "y": {"field": "fraud_volume"}}}
    assert chart_problems(bad, asked) == [
        "the mark is 'bar', not 'line'", "y shows 'fraud_volume', not 'fraud_rate'", "color shows None, not 'merchant'",
        "the data is not written into the chart under data.values"]
    # the ticket for a chart says what to draw, and the ticket for the quality report names every check
    texts = {f.name: (f / "instruction.md").read_text() for f in dabstep_build.write_tasks(tmp_path)}
    assert "The mark is `line`; x is `month`, y is `fraud_rate`, color is `merchant`." in texts["dabstep-build-fraud-trend-chart"]
    assert texts["dabstep-build-data-quality"].count("`payments_") == 4 and "The exact terms" in texts["dabstep-build-data-quality"]


def _local_shell(folder):
    def shell(command: str, timeout: int) -> tuple[str, int]:
        done = subprocess.run(["bash", "-c", command], cwd=folder, capture_output=True, text=True, timeout=timeout)
        return done.stdout + done.stderr, done.returncode
    return shell


def test_the_bash_tool_returns_output_and_exit_code_and_cuts_the_middle(tmp_path):
    bash = make_bash_tool(_local_shell(tmp_path), max_chars=90)
    assert bash.invoke({"command": "echo hello"}) == "hello\n[exit code 0]"
    assert bash.invoke({"command": "ls nothing-here"}).endswith("[exit code 1]") or "[exit code 2]" in bash.invoke({"command": "ls nothing-here"})
    long = bash.invoke({"command": "seq 1 200"})
    assert long.startswith("1\n2\n") and "characters cut" in long and long.endswith("200\n[exit code 0]")


TICKET = Task(id="count-orders", environment="mini-shop", operation="engineer", split="development",
              statement="Write count.txt with the number of orders.", tags={"level": "easy"})


def test_engineer_builds_through_the_shell_and_the_trace_shows_how(tmp_path):
    shop = mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=300)
    path = tmp_path / "model.yaml"
    path.write_text(MODEL, encoding="utf-8")
    model, sandbox = load_model(path), tmp_path / "sandbox"
    sandbox.mkdir()
    script = [
        call("semantic_describe", names=["orders"]),
        call("semantic_compile", metrics=["order_count"]),
        call("bash", command="cat > job.sh <<'X'\necho 300 > count.txt\nX"),
        call("bash", command="bash job.sh && cat count.txt"),
        say("count.txt holds the number of orders."),
    ]
    agents = {layer: EngineerAgent(ScriptedChatModel(script=script), model, "semantic:test", layer=layer)
              for layer in ("none", "read", "compiled")}
    settings = {layer: agent.setting() for layer, agent in agents.items()}
    assert changed(settings["none"], settings["read"]) == ["brain_use"]
    assert changed(settings["read"], settings["compiled"]) == ["brain_use"]
    assert {layer: sorted(t.name for t in a._tools(None, None, None, layer)) for layer, a in agents.items()} == {
        "none": ["bash"], "read": ["bash", "semantic_describe"],
        "compiled": ["bash", "semantic_compile", "semantic_describe", "semantic_query"]}

    with ReadOnlyDuckDB(shop) as query, TraceRecorder(tmp_path / "trace.jsonl") as trace:
        final = agents["compiled"](TICKET, _local_shell(sandbox), query, trace)
    assert final == "count.txt holds the number of orders." and (sandbox / "count.txt").read_text().strip() == "300"
    steps = read_trace(tmp_path / "trace.jsonl")
    tools = [s for s in steps if s["kind"] == "tool"]
    assert [s["name"] for s in tools] == ["semantic_describe", "semantic_compile", "bash", "bash"]
    assert tools[1]["result"].startswith("with rows as (") and "COUNT(order_id)" in tools[1]["result"]
    assert tools[3]["result"].startswith("300\n[exit code 0]")
    used = usage(steps)
    assert used["described"] == 1 and used["compiled_sql"] == 1 and used["metrics"] == ["order_count"]
    # the first message holds the ticket and the outline, and nothing else
    first = agents["compiled"].model.seen[1].content if agents["compiled"].model.seen[0].type == "system" else agents["compiled"].model.seen[0].content
    assert first.startswith(TICKET.statement) and "orders_to_customers" in first
