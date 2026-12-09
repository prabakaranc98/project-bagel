"""Evaluation primitives, traces, the adapter and the mechanical baseline. No model, no network."""

import pytest

from brainharness.brain import Brain
from brainharness.harness.adapters import MiniShopAdapter
from brainharness.harness.adapters.mini_shop import RECOVER
from brainharness.harness.diagnose import diagnose
from brainharness.harness.discover import discover_mechanical
from brainharness.harness.eval import (
    Cost, Record, RecordStore, Setting, Task, Verdict, changed, new_meta,
    paired_bootstrap, pass_all_k, pass_rate, recovery,
)
from brainharness.harness.runner import run_discover
from brainharness.harness.trace import TraceRecorder, read_trace, summarize
from brainharness.workbench import mini_shop

MECHANICAL = Setting(name="mechanical", agent="mechanical-baseline")


@pytest.fixture()
def adapter(tmp_path):
    return MiniShopAdapter(tmp_path / "shop.duckdb", seed=0)


def _record(setting: str, task: str, passed, attempt: int = 1) -> Record:
    return Record(
        run_id=f"{setting}-{task}-{attempt}",
        task=Task(id=task, environment="test", operation="engineer"),
        setting=Setting(name=setting, agent="a"),
        attempt=attempt,
        verdict=Verdict(passed=passed),
        cost=Cost(),
        meta=new_meta(0, "content:test"),
    )


# --- traces -------------------------------------------------------------------------------

def test_a_trace_is_written_read_and_counted(tmp_path):
    path = tmp_path / "run" / "trace.jsonl"
    with TraceRecorder(path) as trace:
        trace.step("node", "plan", event="start")
        trace.step("model", "reason", tokens_in=100, tokens_out=20, usd=0.001)
        trace.step("tool", "sql", args={"sql": "select 1"}, ok=True, rows=1, ms=2.0)
        trace.step("tool", "sql", args={"sql": "select 1"}, ok=True, rows=1, ms=2.0)
        trace.step("tool", "sql", args={"sql": "select x"}, ok=False, error="no column x", ms=1.0)
        trace.step("brain", "key.a", action="propose")
    steps = read_trace(path)
    assert [s["i"] for s in steps] == list(range(6))
    counts = summarize(steps)
    assert counts["tool_calls"] == {"sql": 3}
    assert counts["tool_errors"] == {"sql": 1}
    assert counts["repeated_tool_calls"] == 1
    assert (counts["model_calls"], counts["tokens_in"], counts["tokens_out"]) == (1, 100, 20)
    assert counts["brain_actions"] == {"propose": 1}


def test_a_trace_refuses_an_unknown_kind_and_cuts_long_text(tmp_path):
    with TraceRecorder(tmp_path / "trace.jsonl") as trace:
        with pytest.raises(ValueError):
            trace.step("thought", "x")
        entry = trace.step("tool", "sql", args={"sql": "x" * 20000}, ok=True)
    assert len(entry["args"]["sql"]) < 8100
    assert "more characters" in entry["args"]["sql"]


def test_detectors_point_at_a_part_of_the_harness(tmp_path):
    with TraceRecorder(tmp_path / "trace.jsonl") as trace:
        trace.step("node", "act", event="start")
        for _ in range(3):
            trace.step("tool", "sql", args={"sql": "select x"}, ok=False, error="no column x")
        trace.step("brain", "key.a", action="propose")
        trace.step("brain", "key.a", action="check", passed=False)
    found = {f.detector: f for f in diagnose(read_trace(tmp_path / "trace.jsonl"))}
    assert set(found) == {"repeated_calls", "tool_errors", "error_loops", "rejected_proposals", "unfinished"}
    assert found["tool_errors"].look_at == "tool definition"
    assert found["error_loops"].count == 3
    assert found["unfinished"].message.startswith("act")


# --- scoring ------------------------------------------------------------------------------

def test_pass_rate_leaves_out_attempts_with_no_pass_mark():
    records = [_record("s", "t1", True), _record("s", "t2", False), _record("s", "t3", None)]
    assert pass_rate(records) == 0.5
    assert pass_rate([_record("s", "t3", None)]) is None


def test_pass_all_k_needs_every_attempt_to_pass():
    records = [
        _record("s", "t1", True, 1), _record("s", "t1", True, 2),
        _record("s", "t2", True, 1), _record("s", "t2", False, 2),
    ]
    assert pass_rate(records) == 0.75
    assert pass_all_k(records) == 0.5


def test_paired_bootstrap():
    a = {f"t{i}": 0.0 for i in range(20)}
    assert paired_bootstrap(a, a) == (0.0, 0.0, 0.0)
    assert paired_bootstrap(a, {t: 1.0 for t in a}) == (1.0, 1.0, 1.0)
    mixed = {t: float(i % 2) for i, t in enumerate(a)}
    mean, low, high = paired_bootstrap(a, mixed, seed=1)
    assert mean == 0.5 and low < 0.5 < high
    assert paired_bootstrap(a, mixed, seed=1) == (mean, low, high)  # same seed, same interval
    with pytest.raises(ValueError):
        paired_bootstrap(a, {"other": 1.0})


def test_recovery_matches_on_type_and_anchors_not_on_id():
    truths = [t for t in mini_shop.truths() if t.check]
    renamed = truths[4].model_copy(update={"id": "anything", "anchors": truths[4].anchors[::-1]})
    result = recovery([renamed, mini_shop.falsehoods()[0]], truths)
    assert result["matched"] == [truths[4].id]
    assert result["recall"] == 0.1 and result["precision"] == 0.5
    assert result["extra"] == [mini_shop.falsehoods()[0].id]


def test_only_one_change_between_two_settings_is_a_fair_comparison():
    base = Setting(name="S0", agent="discover-v1", models={"reason": "m1"},
                   surfaces={"prompt.plan": "a1", "tools": "t1"})
    one = base.model_copy(update={"name": "S1", "surfaces": {"prompt.plan": "a2", "tools": "t1"}})
    two = one.model_copy(update={"brain": "b1", "brain_use": ["push"]})
    assert changed(base, base) == []
    assert changed(base, one) == ["surface.prompt.plan"]
    assert changed(base, two) == ["brain", "brain_use", "surface.prompt.plan"]


def test_records_survive_a_round_trip(tmp_path):
    store = RecordStore(tmp_path / "runs" / "records.jsonl")
    assert store.load() == []
    first, second = _record("s", "t1", True), _record("s", "t2", False)
    store.append(first)
    store.append(second)
    assert store.load() == [first, second]


# --- the adapter --------------------------------------------------------------------------

def test_the_probe_reports_what_is_there(adapter):
    profile = adapter.probe()
    assert {t.qualified: t.rows for t in profile.tables} == {
        "catalog.products": 50, "crm.customers": 200, "sales.orders": 1000,
        "sales.order_lines": next(t.rows for t in profile.tables if t.name == "order_lines"),
    }
    assert profile.blockers == []
    assert profile.possible_discovery() == ["structure", "meaning", "connections"]
    assert ("status_code", "INTEGER") in next(t for t in profile.tables if t.name == "orders").columns


def test_the_fingerprint_follows_the_data_not_the_file(tmp_path, adapter):
    again = MiniShopAdapter(tmp_path / "again.duckdb", seed=0)
    other = MiniShopAdapter(tmp_path / "other.duckdb", seed=1)
    assert adapter.fingerprint() == again.fingerprint()
    assert adapter.fingerprint() != other.fingerprint()
    before = adapter.fingerprint()
    mini_shop.apply_drift(adapter.path, "rename_product_id")
    assert adapter.fingerprint() != before


# --- the mechanical baseline --------------------------------------------------------------

def test_the_mechanical_baseline_finds_single_keys_and_joins_and_nothing_else(tmp_path, adapter):
    record = run_discover(adapter, RECOVER, MECHANICAL, discover_mechanical, tmp_path / "run")
    details = record.verdict.details
    assert details["matched"] == [
        "key.customers", "key.orders", "key.products",
        "rel.order_lines.orders", "rel.order_lines.products", "rel.orders.customers",
    ]
    assert details["missed"] == [
        "attr.orders.status_cancelled", "key.order_lines",
        "rule.order_lines.net_price", "rule.order_lines.quantity_positive",
    ]
    assert record.verdict.score == 0.6
    assert record.verdict.passed is None  # a score, not a pass mark
    # Columns that only happen to be unique are admitted too. Their checks pass.
    assert "key.crm.customers.name" in details["extra"]


def test_a_run_leaves_a_brain_a_trace_and_a_record(tmp_path, adapter):
    run_dir = tmp_path / "runs" / "r1"
    record = run_discover(adapter, RECOVER, MECHANICAL, discover_mechanical, run_dir, seed=0)
    assert Record.model_validate_json((run_dir / "record.json").read_text()) == record
    assert record.meta.environment_fingerprint == adapter.fingerprint()
    assert record.trace_path == "r1/trace.jsonl"

    steps = read_trace(run_dir / "trace.jsonl")
    counts = summarize(steps)
    assert record.cost.tool_calls == sum(counts["tool_calls"].values()) > 0
    assert record.cost.model_calls == 0
    assert counts["tool_errors"] == {}
    assert counts["brain_actions"]["propose"] == counts["brain_actions"]["check"]

    brain = Brain.open(run_dir / "brain")
    assert len(brain.deliverable()) == counts["brain_actions"]["propose"]
    # Each relationship's check runs once to decide and once to admit. The detector sees it.
    assert [(f.detector, f.count) for f in diagnose(steps)] == [("repeated_calls", 3)]


def test_only_the_latest_record_of_a_run_is_counted():
    from brainharness.harness.eval import Record, Setting, Task, Verdict, latest, new_meta
    from brainharness.harness.eval.primitives import Cost

    def record(task, passed, error=None):
        details = {"run_error": error} if error else {}
        return Record(run_id=f"{task}-{passed}", task=Task(id=task, environment="e", operation="inquire"),
                      setting=Setting(name="s", agent="a"), verdict=Verdict(passed=passed, details=details),
                      cost=Cost(), meta=new_meta(0, "f"))

    kept = latest([record("t1", False, "RemoteProtocolError"), record("t2", True), record("t1", True)])
    assert sorted((r.task.id, r.verdict.passed) for r in kept) == [("t1", True), ("t2", True)]
