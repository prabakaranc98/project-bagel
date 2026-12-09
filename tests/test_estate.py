"""Discovery stages on a large estate, with no model. Run on the synthetic mini-shop."""

import duckdb
import pytest

from brainharness.brain.semantic import check_model, load_model
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.harness.discover import estate
from brainharness.workbench import mini_shop


@pytest.fixture()
def shop(tmp_path):
    path = mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=300)
    con = duckdb.connect(str(path))
    # a staging view over one table, and a model that joins two staging views, as dbt writes them
    con.execute("create view main.stg_orders as select * from sales.orders")
    con.execute("create view main.stg_customers as select * from crm.customers")
    con.execute("create view main.order_customers as select o.order_id, c.name from main.stg_orders o "
                "join main.stg_customers c on o.customer_id = c.customer_id")
    con.close()
    return path


def test_inventory_and_lineage_trace_a_join_in_code_back_to_tables(shop):
    with ReadOnlyDuckDB(shop) as run:
        inv = estate.inventory(run)
    assert {t.qualified for t in inv.of_kind("table")} >= {"sales.orders", "crm.customers", "sales.order_lines"}
    assert inv.tables["sales.orders"].rows == 300 and inv.tables["main.stg_orders"].kind == "view"
    reads, seen = estate.lineage(inv)
    assert reads["main.stg_orders"] == {"sales.orders"}
    assert reads["main.order_customers"] == {"main.stg_orders", "main.stg_customers"}
    origin = estate.origins(inv, reads)
    assert origin["main.stg_orders"] == "sales.orders" and "main.order_customers" not in origin
    assert estate.joins_on_tables(inv, seen, origin) == {("crm.customers.customer_id", "sales.orders.customer_id")}


def test_keys_are_chosen_without_reading_declared_constraints_and_judged_by_them(shop):
    with ReadOnlyDuckDB(shop) as run:
        inv = estate.inventory(run)
        cands = estate.candidate_keys(run, inv)
        chosen = estate.chosen_keys(cands)
    picked = {t: k.column for t, k in chosen.items()}
    assert {"sales.orders": "order_id", "crm.customers": "customer_id"}.items() <= picked.items()
    # a column that is unique only by accident ranks below a named identifier
    assert all(c.rank == 2 for c in cands["crm.customers"] if c.column == "name")
    judged = estate.judge_keys(chosen, {"sales.orders": ("order_id",), "crm.customers": ("customer_id",)})
    assert judged["right"] == 2 and judged["wrong"] == 0 and judged["missed"] == 0


def test_a_common_identifier_is_not_set_aside_as_bookkeeping():
    # found on data-eng-bench: customer_id appears in many tables and was set aside, losing a key
    tables = [estate.Table("s", f"t{i}", "table", 10, [("customer_id", "int"), ("status", "text"), ("_loaded_at", "ts")])
              for i in range(10)]
    skip = estate.bookkeeping_columns(estate.Inventory(), tables)
    assert "customer_id" not in skip and {"status", "_loaded_at"} <= skip


def test_joins_go_to_the_table_named_after_the_key_and_orphans_are_counted(shop):
    with ReadOnlyDuckDB(shop) as run:
        inv = estate.inventory(run)
        reads, seen = estate.lineage(inv)
        on_tables = estate.joins_on_tables(inv, seen, estate.origins(inv, reads))
        chosen = estate.chosen_keys(estate.candidate_keys(run, inv))
        joins, ambiguous = estate.candidate_joins(run, inv, chosen, on_tables)
        found = {(j.child, j.parent): j for j in joins}
        j = found[("sales.orders.customer_id", "crm.customers.customer_id")]
        assert j.holds and j.seen_in_code and j.orphans == 0
        assert found[("sales.order_lines.order_id", "sales.orders.order_id")].holds
        # the draft is an Ossie model whose keys and joins pass their checks
        model = estate.draft_model("shop_draft", inv, chosen, joins)
    import yaml
    path = shop.parent / "draft.yaml"
    path.write_text(yaml.safe_dump(model, sort_keys=False))
    m = load_model(path)
    with ReadOnlyDuckDB(shop) as run:
        results = check_model(m, run)
    assert [r for r in results if r.kind in ("key", "join") and r.passed is not True] == []
    assert estate.JoinCandidate("a.b.c", "d.e.f", 96, 100, False).mostly()
    assert not estate.JoinCandidate("a.b.c", "d.e.f", 90, 100, False).mostly()


def test_a_join_between_ctes_is_traced_to_the_tables_they_read(tmp_path):
    # found on data-eng-bench: dbt models join CTEs, so an alias names a CTE and not a table
    path = mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=50)
    con = duckdb.connect(str(path))
    con.execute("create view main.fct as with o as (select * from sales.orders), c as (select * from crm.customers) "
                "select o.order_id, c.name from o left join c on o.customer_id = c.customer_id")
    con.close()
    with ReadOnlyDuckDB(path) as run:
        inv = estate.inventory(run)
    reads, seen = estate.lineage(inv)
    assert reads["main.fct"] == {"sales.orders", "crm.customers"}
    assert estate.joins_on_tables(inv, seen, estate.origins(inv, reads)) == {("crm.customers.customer_id", "sales.orders.customer_id")}


def test_a_small_database_is_discovered_whole_as_valid_ossie(shop, tmp_path):
    """Every table and view, typed fields, keys and joins: the layer a Harbor trial gets at setup."""
    import yaml

    with ReadOnlyDuckDB(shop) as run:
        doc = estate.discover_layer(run, "mini_shop")
        relations = len(estate.inventory(run, count_rows=False).tables)
    path = tmp_path / "layer.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False))
    model = load_model(path)
    assert len({d.name for d in model.datasets}) == relations
    assert any(d.primary_key for d in model.datasets) and model.relationships
    assert all(f.datatype is not None for d in model.datasets for f in d.fields or [])


def test_duckdb_types_map_to_ossie_types():
    assert [estate.ossie_datatype(t) for t in ("BIGINT", "VARCHAR", "DECIMAL(18,3)", "TIMESTAMP", "DATE",
                                                "TIMESTAMP WITH TIME ZONE", "INTEGER[]", "BOOLEAN", "DOUBLE")] == [
        "Integer", "String", "Decimal", "DateTime", "Date", "DateTimeTz", "Opaque", "Boolean", "Float"]


def test_columns_that_cannot_be_compared_do_not_stop_discovery(shop, tmp_path):
    """A text column named like an integer key must not stop the run: found on ADE-bench."""
    con = duckdb.connect(str(shop))
    con.execute("create table main.notes (note_id integer, customer_id varchar)")
    con.execute("insert into main.notes values (1, 'fc490ca45c00b1249bbe3554a4fdf6fb'), (2, 'x')")
    con.close()
    with ReadOnlyDuckDB(shop) as run:
        doc = estate.discover_layer(run, "mini_shop")
    assert any(d["name"] == "notes" for d in doc["datasets"])
