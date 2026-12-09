"""An Ossie layer written as dbt semantic models and metrics. No network, no dbt, no model calls."""

import json

import pytest
import yaml

from brainharness.cli import main
from brainharness.harness.bridge.dbt_yaml import (
    SEMANTIC_FILE,
    SPINE_FILE,
    Aggregate,
    Ratio,
    Unsupported,
    classify,
    emit,
)

LAYER = """
version: "0.3.0.dev0"
name: shop
datasets:
  - name: customers
    source: main.stg_customers
    primary_key: [id]
    fields:
      - {name: id, expression: {sql: id}}
      - {name: full_name, expression: {sql: full_name}, description: "In dbt SQL write {{ ref('stg_customers') }}."}
      - {name: signup_date, expression: {sql: signup_date}, datatype: Date}
  - name: orders
    source: main.fct_orders
    description: "One row per order. In dbt SQL write {{ ref('fct_orders') }}."
    primary_key: [order_id]
    fields:
      - {name: order_id, expression: {sql: order_id}}
      - {name: buyer, expression: {sql: buyer}}
      - {name: ordered_at, expression: {sql: ordered_at}, datatype: Date}
      - {name: amount, expression: {sql: amount}, datatype: Decimal, extended_metadata: {default_aggregation: sum}}
      - name: discount
        expression: {sql: discount}
        datatype: Decimal
        extended_metadata: {default_aggregation: none}
        ai_context: {instructions: "Never sum; see {{ ref('fct_orders') }}."}
      - {name: status, expression: {sql: status}, datatype: String}
    metrics:
      - {name: order_count, expression: {sql: "COUNT(*)"}}
      - {name: revenue, expression: {sql: "SUM(orders.amount)"}, description: Money taken.}
      - {name: discount_rate, expression: {sql: "SUM(discount) / NULLIF(SUM(amount), 0)"}}
      - {name: won_orders, expression: {sql: "count(*) filter (where status = 'won')"}}
  - name: order_lines
    source: main.fct_order_lines
    primary_key: [order_id, line_no]
    fields:
      - {name: order_id, expression: {sql: order_id}}
      - {name: line_no, expression: {sql: line_no}}
      - {name: shipped_on, expression: {sql: shipped_on}, datatype: Date}
  - name: products
    source: main.dim_products
    primary_key: [product_id]
    fields:
      - {name: product_id, expression: {sql: product_id}}
      - {name: category, expression: {sql: category}}
    metrics:
      - {name: category_count, expression: {sql: "count(distinct category)"}}
  - name: balances
    source: main.balances_daily
    fields:
      - {name: as_of, expression: {sql: as_of}, datatype: Date}
      - {name: kind, expression: {sql: kind}, datatype: String}
      - {name: account_balance, expression: {sql: account_balance}, extended_metadata: {default_aggregation: sum}}
  - name: raw_payments
    source: raw.payments
    primary_key: [payment_id]
    fields:
      - {name: payment_id, expression: {sql: payment_id}}
      - {name: order_id, expression: {sql: order_id}}
relationships:
  - {name: orders_to_customers, from: orders, to: customers, from_columns: [buyer], to_columns: [id]}
  - {name: payments_to_orders, from: raw_payments, to: orders, from_columns: [order_id], to_columns: [order_id]}
"""

EXTRAS = {"datasets": {"balances": {
    "agg_time_dimension": "AS_OF",
    "measures": [{"name": "latest_balance", "agg": "sum", "expr": "account_balance",
                  "non_additive_dimension": {"name": "AS_OF", "window_choice": "max"}}],
    "non_additive": {"balances_daily_account_balance_sum": {"name": "as_of", "window_choice": "min"}},
}}}


@pytest.fixture()
def project(tmp_path):
    root = tmp_path / "project"
    for model in ("stg_customers", "fct_orders", "fct_order_lines", "dim_products"):
        path = root / "models" / f"{model}.sql"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("select 1 as x\n", encoding="utf-8")
    package = root / "dbt_packages" / "finance" / "models" / "balances_daily.sql"
    package.parent.mkdir(parents=True)
    package.write_text("select 1 as x\n", encoding="utf-8")
    return root


@pytest.fixture()
def out(project):
    result = emit(yaml.safe_load(LAYER), project, EXTRAS)
    return result, yaml.safe_load(result.files[SEMANTIC_FILE])


def _model(doc, name):
    return next(sm for sm in doc["semantic_models"] if sm["name"] == name)


def _entity(sm, name):
    return next(e for e in sm["entities"] if e["name"] == name)


def _metric(doc, name):
    return next(m for m in doc["metrics"] if m["name"] == name)


def _skipped(report, kind, name):
    return [s["why"] for s in report["skipped"] if s["kind"] == kind and s["name"] == name]


def test_the_emitted_yaml_parses_and_declares_a_day_time_spine(out):
    result, doc = out
    assert set(result.files) == {SEMANTIC_FILE, SPINE_FILE}
    assert doc["version"] == 2
    assert {sm["name"] for sm in doc["semantic_models"]} == {
        "stg_customers", "fct_orders", "fct_order_lines", "dim_products", "balances_daily"}
    spine = doc["models"][0]
    assert spine["time_spine"] == {"standard_granularity_column": "date_day"}
    assert spine["columns"] == [{"name": "date_day", "granularity": "day"}]
    assert "date_day" in result.files[SPINE_FILE]
    assert result.report["counts"]["semantic_models"] == 5


def test_a_dataset_that_is_not_a_dbt_model_is_skipped_with_a_reason(out):
    result, _ = out
    assert "not a dbt model" in _skipped(result.report, "dataset", "raw_payments")[0]
    assert "not a semantic model" in _skipped(result.report, "relationship", "payments_to_orders")[0]


def test_a_composite_key_gives_a_primary_entity(out):
    result, doc = out
    lines = _model(doc, "fct_order_lines")
    assert lines["primary_entity"] == "fct_order_lines_row"
    assert all(e["type"] != "primary" for e in lines["entities"])
    # order_id is named as the orders key, so it joins to the order entity.
    assert _entity(lines, "order") == {"name": "order", "type": "foreign", "expr": "order_id"}
    assert {"kind": "primary_entity", "name": "fct_order_lines", "why": "composite key ['order_id', 'line_no']"} \
        in result.report["kept"]
    assert _model(doc, "balances_daily")["primary_entity"] == "balances_daily_row"


def test_a_generic_id_names_the_dataset_and_a_foreign_key_takes_the_targets_name(out):
    _, doc = out
    customers = _model(doc, "stg_customers")
    assert _entity(customers, "customer") == {"name": "customer", "type": "primary", "expr": "id"}
    orders = _model(doc, "fct_orders")
    assert _entity(orders, "order")["type"] == "primary"
    # The column is `buyer`; the entity is the one it points to.
    assert _entity(orders, "customer") == {"name": "customer", "type": "foreign", "expr": "buyer"}
    assert "buyer" not in {d["name"] for d in orders["dimensions"]}


def test_default_aggregation_none_stays_a_dimension_with_no_measure(out):
    _, doc = out
    orders = _model(doc, "fct_orders")
    discount = next(d for d in orders["dimensions"] if d["name"] == "discount")
    assert discount["config"]["meta"]["default_aggregation"] == "none"
    measures = {m["name"]: m for m in orders["measures"]}
    assert not any("discount_none" in name for name in measures)
    assert measures["fct_orders_amount_sum"] == {
        "name": "fct_orders_amount_sum", "agg": "sum", "expr": "amount", "description": "default_aggregation sum of amount."}


def test_metrics_become_measures_counts_are_sums_and_a_division_is_a_ratio(out):
    result, doc = out
    measures = {m["name"]: m for m in _model(doc, "fct_orders")["measures"]}
    assert (measures["order_count"]["agg"], measures["order_count"]["expr"]) == ("sum", "1")
    assert (measures["revenue"]["agg"], measures["revenue"]["expr"]) == ("sum", "amount")
    assert (measures["discount_rate_numerator"]["expr"], measures["discount_rate_denominator"]["expr"]) == ("discount", "amount")
    ratio = _metric(doc, "discount_rate")
    assert ratio["type"] == "ratio"
    assert ratio["type_params"] == {"numerator": "discount_rate_numerator", "denominator": "discount_rate_denominator"}
    for name in ("discount_rate_numerator", "discount_rate_denominator", "revenue"):
        assert _metric(doc, name)["type"] == "simple"
    assert all(m["label"] and m["description"] for m in doc["metrics"])
    assert _metric(doc, "revenue")["description"] == "Money taken."
    assert "FILTER" in _skipped(result.report, "metric", "orders.won_orders")[0]
    assert _model(doc, "fct_orders")["defaults"] == {"agg_time_dimension": "ordered_at"}


def test_a_model_with_no_time_dimension_keeps_no_measure_and_says_why(out):
    result, doc = out
    products = _model(doc, "dim_products")
    assert "measures" not in products and "defaults" not in products
    assert "no time dimension" in _skipped(result.report, "measure", "dim_products.category_count")[0]
    assert "category_count" not in {m["name"] for m in doc["metrics"]}


def test_jinja_in_descriptions_and_meta_is_kept_raw_and_sql_is_not(out):
    _, doc = out
    orders = _model(doc, "fct_orders")
    assert orders["description"] == "{% raw %}One row per order. In dbt SQL write {{ ref('fct_orders') }}.{% endraw %}"
    assert orders["model"] == "ref('fct_orders')"
    discount = next(d for d in orders["dimensions"] if d["name"] == "discount")
    assert discount["config"]["meta"]["ai_context"]["instructions"].startswith("{% raw %}")
    name = next(d for d in _model(doc, "stg_customers")["dimensions"] if d["name"] == "full_name")
    assert name["description"].startswith("{% raw %}") and name["description"].endswith("{% endraw %}")
    status = next(d for d in orders["dimensions"] if d["name"] == "status")
    assert "description" not in status and status["expr"] == "status"


def test_non_additive_dimensions_and_the_time_dimension_come_from_extras(out):
    _, doc = out
    balances = _model(doc, "balances_daily")
    assert balances["defaults"] == {"agg_time_dimension": "as_of"}
    measures = {m["name"]: m for m in balances["measures"]}
    assert measures["latest_balance"]["non_additive_dimension"] == {"name": "as_of", "window_choice": "max"}
    assert measures["balances_daily_account_balance_sum"]["non_additive_dimension"] == {"name": "as_of", "window_choice": "min"}
    assert _metric(doc, "latest_balance")["type_params"] == {"measure": "latest_balance"}


def test_a_non_additive_dimension_that_is_not_a_time_dimension_is_refused(project):
    extras = {"datasets": {"balances": {"non_additive": {"balances_daily_account_balance_sum": {"name": "kind"}}}}}
    result = emit(yaml.safe_load(LAYER), project, extras)
    doc = yaml.safe_load(result.files[SEMANTIC_FILE])
    measure = _model(doc, "balances_daily")["measures"][0]
    assert "non_additive_dimension" not in measure
    assert _skipped(result.report, "non_additive_dimension", "balances_daily.balances_daily_account_balance_sum: kind")


def test_row_counts_add_a_sum_of_one_where_there_is_time(project):
    doc = yaml.safe_load(emit(yaml.safe_load(LAYER), project, row_counts=True).files[SEMANTIC_FILE])
    rows = next(m for m in _model(doc, "stg_customers")["measures"] if m["name"] == "stg_customers_rows")
    assert (rows["agg"], rows["expr"]) == ("sum", "1")


def test_names_are_unique_per_primary_entity_and_reserved_words_are_renamed(tmp_path):
    (tmp_path / "models").mkdir()
    for model in ("fct_a", "fct_b"):
        (tmp_path / "models" / f"{model}.sql").write_text("select 1\n", encoding="utf-8")
    layer = {"datasets": [
        {"name": "a", "source": "fct_a", "primary_key": ["thing_id"],
         "fields": [{"name": "thing_id"}, {"name": "colour"}, {"name": "day", "datatype": "Date"}]},
        {"name": "b", "source": "fct_b", "primary_key": ["thing_id"],
         "fields": [{"name": "thing_id"}, {"name": "colour"}]},
    ]}
    result = emit(layer, tmp_path)
    doc = yaml.safe_load(result.files[SEMANTIC_FILE])
    assert [d["name"] for d in _model(doc, "fct_a")["dimensions"]] == ["colour", "fct_a_day"]
    assert [d["name"] for d in _model(doc, "fct_b")["dimensions"]] == ["fct_b_colour"]
    assert {r["why"] for r in result.report["renamed"]} == {
        "a reserved time word", "another model with primary entity thing has this dimension"}


@pytest.mark.parametrize("sql, expected", [
    ("sum(REVIEW_TOTALS)", Aggregate("sum", "REVIEW_TOTALS")),
    ("COUNT(*)", Aggregate("sum", "1")),
    ("count(user_id)", Aggregate("sum", "case when user_id is not null then 1 else 0 end")),
    ("count(DISTINCT t.user_id)", Aggregate("count_distinct", "user_id")),
    ("avg(minutes)", Aggregate("average", "minutes")),
    ('max("t"."points")', Aggregate("max", '"points"')),
    ("median(x)", Aggregate("median", "x")),
    ("SUM(amount * COALESCE(rate, 1))", Aggregate("sum", "amount * COALESCE(rate, 1)")),
    ("sum(case when note = ')' then 1 else 0 end)", Aggregate("sum", "case when note = ')' then 1 else 0 end")),
    ("(SUM(a)) / NULLIF(SUM(b), 0)", Ratio(Aggregate("sum", "a"), Aggregate("sum", "b"))),
    ("count(*) / count(distinct x)", Ratio(Aggregate("sum", "1"), Aggregate("count_distinct", "x"))),
])
def test_the_classifier_reads_the_forms_our_layers_use(sql, expected):
    assert classify(sql) == expected


@pytest.mark.parametrize("sql, reason", [
    ("count(*) filter (where rank = 1)", "FILTER"),
    ("sum(x) over (partition by y)", "window"),
    ("round(sum(a) * 1.0 / nullif(sum(b), 0), 0)", "round()"),
    ("sum(a) + sum(b)", "more SQL after"),
    ("sum(a) * 1.0 / sum(b)", "not single aggregates"),
    ("sum(a) / sum(b) / sum(c)", "more than one division"),
    ("sum(distinct x)", "no MetricFlow aggregation"),
    ("sum(max(x))", "aggregate inside an aggregate"),
    ("sum(o.amount * o.rate)", "table-qualified"),
    ("amount", "not a single aggregate"),
    ("", "no SQL"),
])
def test_the_classifier_refuses_anything_else_and_says_why(sql, reason):
    with pytest.raises(Unsupported, match=reason.replace("(", r"\(").replace(")", r"\)")):
        classify(sql)


def test_the_command_writes_the_files_and_the_report(tmp_path, project, capsys):
    layer = tmp_path / "layer.yaml"
    layer.write_text(LAYER, encoding="utf-8")
    target = tmp_path / "out"
    assert main(["dbt-emit", str(layer), str(project), str(target), "--row-counts"]) == 0
    assert {p.name for p in target.iterdir()} == {SEMANTIC_FILE, SPINE_FILE, "report.json"}
    assert json.loads((target / "report.json").read_text())["counts"]["semantic_models"] == 5
    assert "semantic models 5" in capsys.readouterr().out
