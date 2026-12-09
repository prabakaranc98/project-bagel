"""The brain's core, exercised on the synthetic mini-shop. No model calls, no network."""

import pytest
from pydantic import ValidationError

from brainharness.brain import Brain, BrainError, Statement, StatementType, Status, check_all, run_check
from brainharness.brain.checks import next_status
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.workbench import mini_shop


@pytest.fixture()
def shop(tmp_path):
    return mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=300)


@pytest.fixture()
def brain(tmp_path):
    return Brain.create(tmp_path / "brain", name="mini-shop", environment=mini_shop.ENVIRONMENT)


def test_a_tested_statement_must_carry_a_check():
    with pytest.raises(ValidationError):
        Statement(id="rule.x", type=StatementType.rule, level=3, statement="x", status=Status.tested)


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        Statement(id="rule.x", type=StatementType.rule, level=3, statement="x", colour="green")


def test_statements_survive_a_round_trip(brain):
    for statement in mini_shop.truths():
        brain.put(statement)
    reopened = Brain.open(brain.root)
    assert len(reopened) == len(mini_shop.truths())
    original = {s.id: s for s in mini_shop.truths()}
    for statement in reopened.all():
        assert statement == original[statement.id]


def test_a_brain_with_another_schema_version_is_refused(brain):
    brain.manifest_path.write_text("name: x\nschema_version: '99'\nenvironment: y\n")
    with pytest.raises(BrainError):
        Brain.open(brain.root)


def test_the_same_seed_gives_the_same_shop(tmp_path):
    a = mini_shop.build(tmp_path / "a.duckdb", seed=3, n_orders=50)
    b = mini_shop.build(tmp_path / "b.duckdb", seed=3, n_orders=50)
    query = "select sum(net_price_cents), count(*) from sales.order_lines"
    with ReadOnlyDuckDB(a) as qa, ReadOnlyDuckDB(b) as qb:
        assert qa(query) == qb(query)


def test_the_connector_cannot_change_the_data(shop):
    with ReadOnlyDuckDB(shop) as run_query:
        with pytest.raises(Exception):
            run_query("delete from sales.orders")


def test_true_statements_are_admitted_and_false_ones_retired(shop, brain):
    for statement in mini_shop.truths() + mini_shop.falsehoods():
        brain.put(statement)
    with ReadOnlyDuckDB(shop) as run_query:
        results = {r.id: r for r in check_all(brain, run_query)}

    with_check = [s for s in mini_shop.truths() if s.check]
    for statement in with_check:
        assert results[statement.id].passed is True, results[statement.id]
        assert brain.get(statement.id).status is Status.tested
    for statement in mini_shop.falsehoods():
        assert results[statement.id].passed is False
        assert brain.get(statement.id).status is Status.retired

    # A statement with no check stays a candidate and is never delivered.
    assert results["metric.revenue"].passed is None
    assert brain.get("metric.revenue").status is Status.candidate
    assert {s.id for s in brain.deliverable()} == {s.id for s in with_check}


def test_a_change_in_the_data_turns_the_affected_statements_stale(shop, brain):
    for statement in mini_shop.truths():
        brain.put(statement)
    with ReadOnlyDuckDB(shop) as run_query:
        check_all(brain, run_query)

    mini_shop.apply_drift(shop, "rename_product_id")

    with ReadOnlyDuckDB(shop) as run_query:
        check_all(brain, run_query, statuses=[Status.tested, Status.endorsed])

    stale = {s.id for s in brain.all(status=Status.stale)}
    assert stale == {"rel.order_lines.products", "rule.order_lines.net_price"}
    assert brain.get("key.orders").status is Status.tested


def test_a_failed_query_counts_as_a_failed_check():
    statement = Statement(id="rule.x", type=StatementType.rule, level=3, statement="x", check="select 1")

    def broken(_sql):
        raise RuntimeError("no such table")

    result = run_check(statement, broken)
    assert result.passed is False and "no such table" in result.error


@pytest.mark.parametrize(
    "current, passed, expected",
    [
        (Status.candidate, True, Status.tested),
        (Status.candidate, False, Status.retired),
        (Status.tested, False, Status.stale),
        (Status.endorsed, False, Status.stale),
        (Status.endorsed, True, Status.endorsed),
        (Status.stale, True, Status.tested),
        (Status.retired, True, Status.retired),
        (Status.candidate, None, Status.candidate),
    ],
)
def test_the_life_of_a_statement(current, passed, expected):
    assert next_status(current, passed) is expected
