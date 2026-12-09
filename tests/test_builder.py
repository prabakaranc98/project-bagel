"""The agent-built layer (alpha A17): what code does before the agents, and what admits their parts.

No model is called. The edge cases come from ADE-bench: camelCase keys, a key name repeated
through dbt's layers, sources named through source(), an empty model, parts without evidence.
"""

import duckdb
import pytest
import yaml
from langchain_core.tools import ToolException

from brainharness.brain.semantic import load_model
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.harness.discover import builder as b


@pytest.fixture()
def project(tmp_path):
    db = tmp_path / "shop.duckdb"
    con = duckdb.connect(str(db))
    con.execute("create table raw_customers (customerId integer, name varchar)")
    con.execute("insert into raw_customers values (1, 'a'), (2, 'b'), (3, 'c')")
    con.execute("create table stg_shop__customers as select customerId as customer_id, name from raw_customers")
    con.execute("create table stg_shop__orders (order_id integer, customer_id integer, amount double, ordered_on date)")
    con.execute("insert into stg_shop__orders values (10, 1, 5.0, '2024-01-01'), (11, 1, 7.0, '2024-01-03'), "
                "(12, 2, 1.0, '2024-01-03')")
    con.execute("create table empty_model (x integer)")
    con.close()
    root = tmp_path / "project"
    (root / "models").mkdir(parents=True)
    (root / "models" / "schema.yml").write_text(yaml.safe_dump({
        "version": 2,
        "sources": [{"name": "shop", "tables": [{"name": "raw_customers", "description": "Customers as loaded."}]}],
        "models": [{"name": "stg_shop__orders", "description": "One row per order.",
                    "columns": [{"name": "order_id", "description": "The order.", "tests": ["unique", "not_null"]},
                                {"name": "amount", "description": "Order value in euros."}]}]}))
    (root / "models" / "stg_shop__orders.sql").write_text(
        "select * from {{ source('shop', 'raw_customers') }} join {{ ref('stg_shop__customers') }} using (customer_id)")
    return root, db


def _documented(project, tmp_path):
    root, db = project
    facts = b.project_facts(root)
    with ReadOnlyDuckDB(db) as run:
        doc = b.documented_layer(run, "shop", facts)
    path = tmp_path / "documented.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False))
    load_model(path)
    return facts, doc, path


def test_the_project_declares_descriptions_tests_lineage_and_sources(project):
    facts = b.project_facts(project[0])
    assert facts.declared["stg_shop__orders"]["columns"]["order_id"]["tests"] == {"unique", "not_null"}
    assert facts.reads["stg_shop__orders"] == {"raw_customers", "stg_shop__customers"}
    assert facts.sources["raw_customers"] == ("shop", "raw_customers")


def test_the_documented_layer_names_tables_as_they_are_and_says_how_dbt_names_them(project, tmp_path):
    _, doc, _ = _documented(project, tmp_path)
    sets = {d["name"]: d for d in doc["datasets"]}
    assert set(sets) == {"raw_customers", "stg_shop__customers", "stg_shop__orders", "empty_model"}
    orders = sets["stg_shop__orders"]
    assert orders["description"].startswith("One row per order.") and "ref('stg_shop__orders')" in orders["description"]
    assert next(f for f in orders["fields"] if f["name"] == "amount")["description"] == "Order value in euros."
    assert "source('shop', 'raw_customers')" in sets["raw_customers"]["description"]
    assert sets["raw_customers"]["primary_key"] == ["customerId"]  # a camelCase key
    joins = {(r["from"], r["to"]) for r in doc.get("relationships", [])}
    assert ("stg_shop__orders", "stg_shop__customers") in joins  # the staging copy owns customer_id


def test_a_part_enters_only_with_evidence_and_passing_checks(project, tmp_path):
    _, _, path = _documented(project, tmp_path)
    builder = b.Builder(path, project[1])
    with pytest.raises(ToolException):
        builder.note("stg_shop__orders", "Orders are never refunded.", "select 1 where false", "p")
    assert "admitted" in builder.note("stg_shop__orders.amount", "Additive: sum it over orders.",
                                      "select amount from stg_shop__orders", "p")
    with pytest.raises(ToolException):
        builder.key("stg_shop__orders", ["customer_id"], "p")  # not unique
    assert "admitted" in builder.key("stg_shop__orders", ["order_id", "customer_id"], "p")  # a composite key
    with pytest.raises(ToolException):
        builder.join("stg_shop__orders", ["order_id"], "stg_shop__customers", ["customer_id"], "p")  # no match
    assert "admitted" in builder.metric("stg_shop__orders", "order_value", "sum(amount)", "Value of the orders.", "p")
    assert [p.kind for p in builder.parts] == ["note", "key", "metric"]


def test_a_refuted_part_is_left_out_when_the_layer_is_assembled(project, tmp_path):
    _, _, path = _documented(project, tmp_path)
    builder = b.Builder(path, project[1])
    builder.describe("stg_shop__orders", "One row per order, all channels.", "p")
    builder.note("stg_shop__orders.amount", "Additive: sum it over orders.", "select amount from stg_shop__orders", "p")
    builder.refute(1, "amount includes tax", "select amount from stg_shop__orders where amount > 0")
    editor, kept = b.assemble(path, project[1], builder.parts)
    assert [p.kind for p in kept] == ["describe"]
    orders = next(d for d in editor.doc["datasets"] if d["name"] == "stg_shop__orders")
    assert "ai_context" not in next(f for f in orders["fields"] if f["name"] == "amount")


def test_hard_cases_list_what_code_could_not_decide(project, tmp_path):
    facts, doc, _ = _documented(project, tmp_path)
    cases = b.hard_cases(doc, facts, [d["name"] for d in doc["datasets"]])
    assert any(c.startswith("empty_model: empty") for c in cases)


def test_the_improver_sees_a_task_without_its_tests(tmp_path):
    """The digest holds the ticket, the commands, the changes and the verdict; nothing from tests/ or verifier/."""
    import json

    from brainharness.harness.learn.ade import digest

    trial = tmp_path / "ade-bench-x001__abc"
    (trial / "agent").mkdir(parents=True)
    (trial / "verifier").mkdir()
    (trial / "verifier" / "secret.txt").write_text("EXPECTED OUTPUT")
    (trial / "result.json").write_text(json.dumps({"verifier_result": {"rewards": {"reward": 0.0}}}))
    (trial / "agent" / "record.json").write_text(json.dumps({"final": "Done."}))
    (trial / "agent" / "trace.jsonl").write_text(json.dumps({"kind": "tool", "name": "bash", "args": {"command": "dbt run"}}) + "\n")
    (trial / "agent" / "changes.diff").write_text("+select 1")
    text = digest(trial, "Fix the model.")
    assert "FAILED" in text and "dbt run" in text and "+select 1" in text and "EXPECTED" not in text


def test_the_program_sandbox_is_read_only_and_offline(tmp_path):
    """Programs see the database and the project read-only, with no network; only /work is kept."""
    from brainharness.harness.discover.sandbox import PythonSandbox, clip

    box = PythonSandbox(tmp_path / "db.duckdb", tmp_path / "project", tmp_path / "work")
    cmd = box.command("step_01.py")
    assert cmd[cmd.index("--network") + 1] == "none"
    assert any(a.endswith(":/data/db.duckdb:ro") for a in cmd) and any(a.endswith(":/project:ro") for a in cmd)
    assert any(a.endswith(":/work") for a in cmd)
    assert "more characters" in clip("x" * 20_000) and len(clip("x" * 20_000)) < 8_200


def test_the_first_message_shows_notes_and_puts_the_tickets_tables_first(project, tmp_path):
    """Notes reach the first message; the datasets a ticket names come whole, the rest in one line."""
    from brainharness.brain.semantic import outline
    from brainharness.harness.engineer.agent import named_in

    _, _, path = _documented(project, tmp_path)
    builder = b.Builder(path, project[1])
    builder.note("stg_shop__orders.amount", "Additive: sum it over orders.", "select amount from stg_shop__orders", "p")
    model = builder.model()
    assert "note: amount: Additive: sum it over orders." in outline(model)
    focus = named_in("Fix the totals in stg_shop__orders.sql please", model)
    assert focus == {"stg_shop__orders"}
    text = outline(model, focus=focus)
    assert "the datasets the ticket names, in full" in text and "fields: order_id" in text
    assert "  raw_customers (main.raw_customers; key: customerId)" in text


def test_a_ticket_names_a_table_in_its_own_words(project, tmp_path):
    """"customers" in a ticket names stg_shop__customers; an exact match missed such tables on ADE-bench."""
    from brainharness.harness.engineer.agent import named_in

    _, _, path = _documented(project, tmp_path)
    model = b.Builder(path, project[1]).model()
    assert "stg_shop__customers" in named_in("Add the customers' names to the report", model)
    assert named_in("Fix the macro in the project config", model) == set()


def test_field_metadata_keys_the_compiler_and_the_validator(project, tmp_path):
    """The tools that let a builder check its own work: Ossie's field metadata, alternate keys, compile, validate."""
    from pathlib import Path

    _, doc, path = _documented(project, tmp_path)
    orders = next(d for d in doc["datasets"] if d["name"] == "stg_shop__orders")
    assert next(f for f in orders["fields"] if f["name"] == "ordered_on")["dimension"] == {"is_time": True}
    builder = b.Builder(path, project[1])
    assert "admitted" in builder.field("stg_shop__orders.amount", "Order value in euros.", "sum", ["revenue"])
    with pytest.raises(ToolException):
        builder.field("stg_shop__orders.amount", default_aggregation="total")  # not an Ossie aggregation
    with pytest.raises(ToolException):
        builder.unique_key("stg_shop__orders", ["customer_id"])  # not unique
    builder.metric("stg_shop__orders", "order_value", "sum(amount)", "Value of the orders.", "p")
    assert "13.0" in builder.compile(["order_value"], [])
    if (Path(__file__).resolve().parents[1] / "external" / "ossie" / "validation" / "validate.py").exists():
        assert "PASSED" in builder.validate()


def test_a_one_time_layer_is_filtered_to_what_a_task_holds(project, tmp_path):
    """A table the task's estate lacks leaves the layer, with its joins and every sentence that names it."""
    _, doc, _ = _documented(project, tmp_path)
    orders = next(d for d in doc["datasets"] if d["name"] == "stg_shop__orders")
    orders["description"] = "One row per order. Customers come from stg_shop__customers."
    kept, dropped = b.filter_to(doc, {"stg_shop__orders", "raw_customers", "empty_model"})
    assert dropped == ["stg_shop__customers"]
    assert "stg_shop__customers" not in str(kept)
    assert next(d for d in kept["datasets"] if d["name"] == "stg_shop__orders")["description"] == "One row per order."
