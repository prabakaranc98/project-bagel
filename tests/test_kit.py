"""The floor of the agent kit, and Discover built on it. A scripted model: no key, no network."""

import pytest

from brainharness.brain import Brain, Status
from brainharness.harness.adapters import MiniShopAdapter
from brainharness.harness.adapters.mini_shop import RECOVER
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.harness.diagnose import diagnose
from brainharness.harness.discover import DiscoverAgent
from brainharness.harness.eval import changed
from brainharness.harness.kit import Limits, Meter, ScriptedChatModel, call, make_sql_tool, say
from brainharness.harness.runner import run_discover
from brainharness.harness.trace import read_trace, summarize
from brainharness.workbench import mini_shop

LINES = "sales.order_lines"
KEY_CHECK = f"select order_id, line_no from {LINES} group by order_id, line_no having count(*) > 1"


@pytest.fixture()
def adapter(tmp_path):
    return MiniShopAdapter(tmp_path / "shop.duckdb", seed=0)


def propose(type, statement, anchors, check):
    return call("propose", type=type, statement=statement, anchors=anchors, check=check)


# --- the pieces ---------------------------------------------------------------------------

def test_the_sql_tool_shows_columns_cuts_long_results_and_returns_errors_as_text(adapter):
    with ReadOnlyDuckDB(adapter.path) as run:
        sql = make_sql_tool(run, max_rows=5)
        short = sql.invoke({"query": "select customer_id, name from crm.customers order by 1 limit 2"})
        assert short.splitlines() == ["customer_id | name", "1 | Customer 1", "2 | Customer 2", "(2 rows)"]
        long = sql.invoke({"query": "select order_id from sales.orders order by 1"})
        assert len(long.splitlines()) == 7 and "first 5 rows shown" in long
        assert "not found" in sql.invoke({"query": "select nothing_here from sales.orders"})
        assert "read-only" in sql.invoke({"query": "create table crm.x (a integer)"})


def test_the_meter_counts_and_names_the_first_limit_reached():
    meter = Meter(Limits(model_calls=2, tool_calls=5, usd=1.0), price_in=2.0, price_out=10.0)
    assert meter.reached() is None
    assert meter.add_model_call(1_000_000, 100_000) == pytest.approx(3.0)
    assert meter.reached() == "money limit ($1.00)"
    meter.add_model_call(10, 10)
    assert meter.reached() == "model call limit (2)"
    line = meter.line()
    assert line.startswith("[meter] model calls 2 of 2 · tool calls 0 of 5 · context 10 tokens")
    assert "$3.000 of $1.00" in line
    assert "$" not in Meter(Limits()).line()  # no prices, so no money is shown


# --- the agent, end to end ----------------------------------------------------------------

def test_discover_on_the_floor_with_a_scripted_model(tmp_path, adapter):
    script = [
        call("sql", query=f"select count(*) as n from {LINES}"),
        call("sql", query="select nothing_here from sales.orders"),
        # the two-column key, which the mechanical baseline cannot find
        propose("key", "order_id with line_no identifies one order line.",
                [f"{LINES}.order_id", f"{LINES}.line_no"], KEY_CHECK),
        # false: line_no repeats across orders
        propose("key", "line_no identifies one order line.", [f"{LINES}.line_no"],
                f"select line_no from {LINES} group by line_no having count(*) > 1"),
        # three proposals the tool refuses
        propose("rule", "x", ["sales.orders.no_such_column"], "select 1 from sales.orders where false"),
        propose("rule", "No order is cancelled.", ["sales.orders.status_code"], "select 1 where false"),
        propose("rule", "quantity is positive.", [f"{LINES}.quantity"], f"select * frm {LINES}"),
        propose("rule", "quantity is at least one.", [f"{LINES}.quantity"],
                f"select order_id from {LINES} where quantity < 1"),
        # the same key again
        propose("key", "order_id and line_no together are the key.",
                [f"{LINES}.line_no", f"{LINES}.order_id"], KEY_CHECK),
        say("Recorded one key and one rule."),
    ]
    model = ScriptedChatModel(script=script)
    agent = DiscoverAgent(model, RECOVER)
    run_dir = tmp_path / "runs" / "agent-1"
    record = run_discover(adapter, RECOVER, agent.setting(), agent, run_dir)

    # judged by the environment, exactly as the mechanical baseline is
    assert record.verdict.details["matched"] == ["key.order_lines", "rule.order_lines.quantity_positive"]
    assert record.verdict.details["extra"] == []
    assert record.verdict.score == 0.2
    assert "run_error" not in record.verdict.details

    # the brain: two admitted, the false one kept as retired, the refused ones not recorded
    brain = Brain.open(run_dir / "brain")
    assert sorted((s.status, s.id) for s in brain.all()) == sorted([
        (Status.tested, f"key.{LINES}.line_no-{LINES}.order_id"),
        (Status.retired, f"key.{LINES}.line_no"),
        (Status.tested, f"rule.{LINES}.quantity"),
    ])
    assert all(s.found_by == "discover-floor" for s in brain.all())

    # the trace holds every model call, tool call and brain action
    steps = read_trace(run_dir / "trace.jsonl")
    counts = summarize(steps)
    assert counts["model_calls"] == len(script) == record.cost.model_calls
    assert counts["tool_calls"] == {"sql": 2, "propose": 7}
    assert counts["tool_errors"] == {"sql": 1, "propose": 3}
    assert counts["brain_actions"] == {"propose": 3, "check": 3, "refused": 3, "duplicate": 1}
    assert record.cost.tokens_in == counts["tokens_in"] > 0
    refused = [s["reason"] for s in steps if s.get("action") == "refused"]
    assert "not a column of this database" in refused[0]
    assert "never reads sales.orders" in refused[1]
    assert "did not run" in refused[2]

    # the model was shown the meter after a tool result, and how the proposals went
    results = [m.content for m in model.seen if m.type == "tool"]
    assert results[0].splitlines()[:2] == ["n", str(next(t.rows for t in adapter.probe().tables if t.name == "order_lines"))]
    assert all("\n[meter] model calls " in text for text in results)
    assert results[2].startswith(f"admitted as key.{LINES}.line_no-{LINES}.order_id")
    assert results[3].startswith("rejected: the check returned 4 rows")
    assert results[4].startswith("refused: not a column of this database")
    assert results[8].startswith("already in the brain as")

    # and the rules read the agent's trace like any other
    found = {f.detector: f for f in diagnose(steps)}
    assert set(found) == {"tool_errors", "error_loops", "rejected_proposals"}
    assert found["error_loops"].message.startswith("propose failed 3 times in a row")
    assert found["rejected_proposals"].count == 1


def test_a_limit_ends_the_run_and_the_record_is_still_written(tmp_path, adapter):
    looping = ScriptedChatModel(script=[call("sql", query="select 1 as one")])
    agent = DiscoverAgent(looping, RECOVER, Limits(model_calls=3))
    record = run_discover(adapter, RECOVER, agent.setting(), agent, tmp_path / "run")
    assert agent.stopped == "model call limit (3)"
    assert (record.cost.model_calls, record.cost.tool_calls) == (3, 3)
    assert record.verdict.score == 0.0
    steps = read_trace(tmp_path / "run" / "trace.jsonl")
    assert steps[-1]["event"] == "end" and steps[-1]["final"].startswith("Stopped by the harness")
    assert {f.detector for f in diagnose(steps)} == {"repeated_calls", "stopped_at_limit"}


def test_a_run_that_fails_still_leaves_a_trace_and_a_record(tmp_path, adapter):
    class Broken(ScriptedChatModel):
        def _generate(self, *args, **kwargs):
            raise RuntimeError("the provider is down")

    agent = DiscoverAgent(Broken(script=[say("never")]), RECOVER)
    record = run_discover(adapter, RECOVER, agent.setting(), agent, tmp_path / "run")
    assert record.verdict.details["run_error"] == "RuntimeError: the provider is down"
    steps = read_trace(tmp_path / "run" / "trace.jsonl")
    assert [s["ok"] for s in steps if s["kind"] == "model"] == [False]
    assert "unfinished" in {f.detector for f in diagnose(steps)}


# --- parts with versions ------------------------------------------------------------------

def test_every_part_of_the_agent_has_a_version_and_one_edit_is_one_change():
    model = ScriptedChatModel(script=[say("done")])
    base = DiscoverAgent(model, RECOVER).setting()
    assert set(base.surfaces) == {
        "prompt", "graph", "tools", "context", "meter", "budget", "sandbox", "tool.sql", "tool.propose",
    }
    assert base.surfaces["tools"] == "propose,sql"
    assert base.models == {"reason": "scripted"}
    assert base == DiscoverAgent(model, RECOVER).setting()  # the same agent, the same versions

    edited = DiscoverAgent(model, RECOVER, prompt="You are in a database.").setting()
    assert changed(base, edited) == ["surface.prompt"]
    tighter = DiscoverAgent(model, RECOVER, Limits(model_calls=10)).setting()
    assert changed(base, tighter) == ["surface.budget"]
    fewer_rows = DiscoverAgent(model, RECOVER, max_rows=10).setting()
    assert changed(base, fewer_rows) == ["surface.tool.sql"]


def test_the_floor_prompt_is_short_and_describes_both_tools():
    prompt = DiscoverAgent(ScriptedChatModel(script=[say("done")]), RECOVER).prompt
    assert len(prompt.split()) <= 220
    assert "`sql`" in prompt and "`propose`" in prompt and "meter" in prompt
    assert mini_shop.ENVIRONMENT not in prompt  # nothing about one environment


def test_a_dropped_connection_is_tried_again_and_any_other_error_is_not(tmp_path, adapter):
    # found with a real provider: one call in three ended as "server disconnected", and the run was lost
    from langchain_core.messages import AIMessage

    from brainharness.harness.kit import KitMiddleware
    from brainharness.harness.trace import TraceRecorder

    class RemoteProtocolError(Exception):
        pass

    class Request:
        model = "scripted"
        messages = []

    class Response:
        result = [AIMessage(content="ok", usage_metadata={"input_tokens": 3, "output_tokens": 1, "total_tokens": 4})]

    calls = {"n": 0}

    def flaky(request):
        calls["n"] += 1
        if calls["n"] < 3:
            raise RemoteProtocolError("Server disconnected without sending a response.")
        return Response()

    with TraceRecorder(tmp_path / "trace.jsonl") as trace:
        kit = KitMiddleware(Meter(Limits()), trace)
        kit.retry_waits = (0.0, 0.0)
        assert kit.wrap_model_call(Request(), flaky) is not None and calls["n"] == 3
        assert kit.meter.model_calls == 1  # only the call that answered is counted

        def broken(request):
            raise ValueError("the model rejected the request")

        with pytest.raises(ValueError):
            kit.wrap_model_call(Request(), broken)
    steps = read_trace(tmp_path / "trace.jsonl")
    assert [(s["ok"], s.get("retried")) for s in steps] == [(False, True), (False, True), (True, None), (False, False)]


def test_a_renamed_transport_error_is_retried():
    """langchain_openai wraps openai's APIConnectionError as OpenAIConnectionError; the kit must
    see through the new name. Found when dropped connections ended runs that were never retried."""
    from brainharness.harness.kit.middleware import is_transport_error

    class APIConnectionError(Exception):
        pass

    class OpenAIConnectionError(APIConnectionError):
        pass

    assert is_transport_error(OpenAIConnectionError("Connection error."))
    assert not is_transport_error(ValueError("the model rejected the request"))
