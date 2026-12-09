"""The semantic part of a brain, in the Apache Ossie format, checked against data. No network."""

import json

import pytest

from brainharness.brain.semantic import check_model, load_model, outline
from brainharness.harness.adapters import DabstepAdapter, DuckDBAdapter, dabstep
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.workbench import mini_shop

GOOD = """
version: "0.3.0.dev0"
name: mini_shop
description: A small shop.
datasets:
  - name: orders
    source: sales.orders
    primary_key: [order_id]
    fields:
      - {name: order_id, expression: {sql: order_id}}
      - {name: customer_id, expression: {sql: customer_id}}
      - {name: is_cancelled, expression: {sql: "status_code = 7"}}
    metrics:
      - {name: order_count, expression: {sql: COUNT(order_id)}}
  - name: order_lines
    source: sales.order_lines
    primary_key: [order_id, line_no]
    fields:
      - {name: order_id, expression: {sql: order_id}}
      - {name: line_no, expression: {sql: line_no}}
      - {name: net_price_cents, expression: {sql: net_price_cents}}
    metrics:
      - {name: revenue_cents, expression: {sql: SUM(net_price_cents)}}
  - name: customers
    source: crm.customers
    primary_key: [customer_id]
    fields:
      - {name: customer_id, expression: {sql: customer_id}}
relationships:
  - {name: orders_to_customers, from: orders, to: customers, from_columns: [customer_id], to_columns: [customer_id]}
  - {name: lines_to_orders, from: order_lines, to: orders, from_columns: [order_id], to_columns: [order_id]}
metrics:
  - {name: revenue_per_customer, expression: {sql: SUM(order_lines.net_price_cents) / COUNT(DISTINCT customers.customer_id)}}
"""


@pytest.fixture()
def shop(tmp_path):
    return mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=300)


def _model(tmp_path, text):
    path = tmp_path / "model.yaml"
    path.write_text(text, encoding="utf-8")
    return load_model(path)


def test_a_true_semantic_model_passes_every_check(tmp_path, shop):
    model = _model(tmp_path, GOOD)
    with ReadOnlyDuckDB(shop) as run:
        results = check_model(model, run)
    assert [r for r in results if r.passed is False] == []
    by_name = {r.name: r for r in results}
    assert by_name["orders.order_count"].detail == "= 300"
    assert by_name["order_lines primary key (order_id, line_no)"].passed is True
    assert by_name["lines_to_orders"].passed is True
    # a metric that spans datasets is compiled, then run
    assert by_name["revenue_per_customer"].passed is True
    assert by_name["revenue_per_customer"].detail.startswith("= ")


def test_a_wrong_key_and_a_wrong_join_are_each_caught(tmp_path, shop):
    wrong = (GOOD
             .replace("primary_key: [order_id, line_no]", "primary_key: [line_no]")       # not unique
             .replace("from_columns: [customer_id], to_columns: [customer_id]",
                      "from_columns: [order_id], to_columns: [customer_id]"))              # orders 201+ match no customer
    with ReadOnlyDuckDB(shop) as run:
        failed = {r.name: r.detail for r in check_model(_model(tmp_path, wrong), run) if r.passed is False}
    assert set(failed) == {"order_lines primary key (line_no)", "orders_to_customers"}
    assert "repeated values" in failed["order_lines primary key (line_no)"]
    assert "100 rows of orders have no match in customers" in failed["orders_to_customers"]


def test_a_field_that_does_not_run_is_caught_and_its_joins_are_not_guessed(tmp_path, shop):
    wrong = GOOD.replace('"status_code = 7"', "no_such_column")
    with ReadOnlyDuckDB(shop) as run:
        results = {r.name: r for r in check_model(_model(tmp_path, wrong), run)}
    assert results["orders.is_cancelled"].passed is False
    assert "no_such_column" in results["orders.is_cancelled"].detail
    # both joins touch orders, so neither is reported as holding or failing
    assert results["orders_to_customers"].passed is None
    assert results["lines_to_orders"].passed is None


def test_a_file_that_is_not_valid_ossie_is_refused(tmp_path):
    with pytest.raises(Exception):
        _model(tmp_path, 'version: "0.3.0.dev0"\nname: empty\ndatasets: []\n')
    with pytest.raises(Exception):
        _model(tmp_path, GOOD.replace("relationships:", "relationship:"))  # an unknown key


def test_the_outline_names_datasets_keys_joins_and_metrics(tmp_path):
    text = outline(_model(tmp_path, GOOD))
    assert "order_lines  (sales.order_lines; key: order_id, line_no)" in text
    assert "lines_to_orders: order_lines.order_id = orders.order_id  (ManyToOne)" in text
    assert "metrics across datasets: revenue_per_customer" in text


def test_the_dabstep_loader_builds_five_tables_from_context_files(tmp_path):
    ctx = tmp_path / "context"
    ctx.mkdir()
    (ctx / "payments.csv").write_text("psp_reference,merchant,eur_amount\n1,A,10.5\n2,A,3.0\n")
    (ctx / "merchant_data.json").write_text(json.dumps(
        [{"merchant": "A", "capture_delay": "1", "acquirer": ["x", "y"], "merchant_category_code": 5812, "account_type": "R"}]))
    (ctx / "fees.json").write_text(json.dumps([{"ID": 1, "card_scheme": "S", "aci": ["A"], "fixed_amount": 0.1, "rate": 19}]))
    (ctx / "merchant_category_codes.csv").write_text(",mcc,description\n0,5812,Eating Places\n")
    (ctx / "acquirer_countries.csv").write_text(",acquirer,country_code\n0,x,NL\n")

    adapter = DabstepAdapter(tmp_path / "dabstep.duckdb", ctx)
    profile = adapter.probe()
    tables = {t.name: dict(t.columns) for t in profile.tables}
    assert set(tables) == {"payments", "merchants", "fees", "merchant_category_codes", "acquirer_countries"}
    assert tables["merchant_category_codes"] == {"mcc": "BIGINT", "description": "VARCHAR"}  # counter dropped, code a number
    assert "acquirers" in tables["merchants"]
    assert isinstance(adapter, DuckDBAdapter)
    with pytest.raises(FileNotFoundError):
        dabstep.build(tmp_path / "nowhere", tmp_path / "x.duckdb")


def test_every_layer_a_run_used_can_be_found(tmp_path):
    """A result is reproducible only if the layer it used still exists: runs name it by its hash."""
    import json

    from brainharness.harness.inquire import model_version
    from brainharness.harness.layers import unresolved

    kept = tmp_path / "brains" / "x" / "semantic_model.yaml"
    kept.parent.mkdir(parents=True)
    kept.write_text("version: 0.3.0.dev0\nname: x\ndatasets: []\n")
    runs = tmp_path / "runs" / "label"
    runs.mkdir(parents=True)
    lines = [{"run_id": "a", "setting": {"brain": model_version(kept)}},
             {"run_id": "b", "setting": {"brain": "semantic:000000000000"}}]
    (runs / "records.jsonl").write_text("\n".join(json.dumps(r) for r in lines) + "\n")
    assert unresolved(tmp_path) == {"semantic:000000000000": 1}


def test_the_quality_checklist_counts_what_ossie_offers():
    """Validity is the floor; the checklist measures what a valid layer leaves out."""
    from brainharness.brain.quality import checklist, score

    doc = {"name": "m", "datasets": [{"name": "orders", "source": "main.orders", "primary_key": ["id"], "description": "One row per order.",
           "fields": [{"name": "id", "expression": {"sql": "id"}, "datatype": "Integer"},
                      {"name": "placed_on", "expression": {"sql": "placed_on"}, "datatype": "Date", "dimension": {"is_time": True}},
                      {"name": "amount", "expression": {"sql": "amount"}, "datatype": "Float",
                       "extended_metadata": {"default_aggregation": "sum"}, "description": "Euros."}]}]}
    items = {i.name: i for i in checklist(doc)}
    assert items["time fields marked is_time"].share == 1.0
    assert items["measures with an aggregation hint"].share == 1.0  # the key is not counted as a measure
    assert items["fields described"].has == 1 and items["joins with a cardinality"].share is None
    assert 0 < score(doc) < 1
