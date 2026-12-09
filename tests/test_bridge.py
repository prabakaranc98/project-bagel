"""The activation layer: the compiler, the semantic tools, and Inquire on top. No network."""

import json

import pytest

from brainharness.brain.compile import CompileError, Filter, compile_query
from brainharness.brain.semantic import load_model, outline
from brainharness.harness.bridge import describe, make_semantic_tools, tables_read, usage
from brainharness.harness.adapters import DabstepAdapter, DuckDBAdapter, dabstep
from brainharness.harness.adapters.dabstep_scorer import question_scorer
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.harness.eval import Task, Verdict, changed
from brainharness.harness.inquire import InquireAgent, extract_answer
from brainharness.harness.kit import ScriptedChatModel, call, say
from brainharness.harness.runner import run_inquire
from brainharness.harness.trace import read_trace
from brainharness.workbench import mini_shop

MODEL = """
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
      - {name: status_code, expression: {sql: status_code}, description: The order's state.}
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
      - {name: name, expression: {sql: name}}
      - {name: is_test_account, expression: {sql: is_test_account}}
relationships:
  - {name: orders_to_customers, from: orders, to: customers, from_columns: [customer_id], to_columns: [customer_id]}
  - {name: lines_to_orders, from: order_lines, to: orders, from_columns: [order_id], to_columns: [order_id]}
metrics:
  - {name: revenue_per_customer, expression: {sql: SUM(order_lines.net_price_cents) / COUNT(DISTINCT customers.customer_id)}}
"""


@pytest.fixture()
def shop(tmp_path):
    return mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=300)


@pytest.fixture()
def model(tmp_path):
    path = tmp_path / "model.yaml"
    path.write_text(MODEL, encoding="utf-8")
    return load_model(path)


def test_a_metric_by_a_dimension_matches_sql_written_by_hand(model, shop):
    plan = compile_query(model, metrics=["order_count"], dimensions=["is_cancelled"], order_by=["is_cancelled"])
    assert plan.base == "orders" and plan.joins == ()
    assert plan.fields == ("orders.is_cancelled", "orders.order_id")
    with ReadOnlyDuckDB(shop) as run:
        by_hand = run("select status_code = 7, count(order_id) from sales.orders group by 1 order by 1")
        assert run(plan.sql) == by_hand


def test_joins_are_followed_only_towards_the_one_side(model, shop):
    # order lines -> orders -> customers: each line has one order and one customer, so sums are safe
    plan = compile_query(model, metrics=["revenue_cents"], dimensions=["customers.is_test_account"])
    assert plan.base == "order_lines"
    assert plan.datasets == ("order_lines", "orders", "customers")
    assert plan.joins == ("lines_to_orders", "orders_to_customers")
    with ReadOnlyDuckDB(shop) as run:
        by_hand = run(
            "select c.is_test_account, sum(l.net_price_cents) from sales.order_lines l "
            "join sales.orders o using (order_id) join crm.customers c using (customer_id) group by 1")
        assert sorted(run(plan.sql)) == sorted(by_hand)

    # orders -> order lines would repeat each order once per line and inflate the count
    with pytest.raises(CompileError, match="no join from orders to order_lines"):
        compile_query(model, metrics=["order_count"], dimensions=["order_lines.line_no"])


def test_a_metric_across_datasets_compiles_and_runs(model, shop):
    plan = compile_query(model, metrics=["revenue_per_customer"])
    assert plan.base == "order_lines" and "customers" in plan.datasets
    with ReadOnlyDuckDB(shop) as run:
        by_hand = run(
            "select sum(l.net_price_cents) / count(distinct o.customer_id) "
            "from sales.order_lines l join sales.orders o using (order_id)")
        assert run(plan.sql)[0][0] == pytest.approx(by_hand[0][0])


def test_the_compiler_refuses_what_the_model_does_not_hold(model):
    with pytest.raises(CompileError, match="no metric 'profit'"):
        compile_query(model, metrics=["profit"])
    with pytest.raises(CompileError, match="no field 'colour'"):
        compile_query(model, metrics=["order_count"], dimensions=["colour"])
    with pytest.raises(CompileError, match="different datasets"):
        compile_query(model, metrics=["order_count", "revenue_cents"])
    with pytest.raises(CompileError, match="exists on"):  # customer_id is on orders and on customers
        compile_query(model, dimensions=["customer_id"])
    with pytest.raises(CompileError, match="unknown operator"):
        compile_query(model, metrics=["order_count"], filters=[Filter("status_code", "~", 7)])
    with pytest.raises(CompileError, match="cannot order by"):
        compile_query(model, metrics=["order_count"], order_by=["revenue"])


def test_a_result_can_be_ordered_by_a_name_the_way_the_caller_wrote_it(model, shop):
    # found in a trace: the agent grouped by orders.status_code, ordered by the same words, and was refused
    plan = compile_query(model, metrics=["order_count"], dimensions=["orders.status_code"],
                         order_by=["orders.status_code desc"])
    with ReadOnlyDuckDB(shop) as run:
        assert run(plan.sql) == run("select status_code, count(order_id) from sales.orders group by 1 order by 1 desc")


def test_filters_are_written_as_values_never_as_code(model, shop):
    plan = compile_query(
        model, metrics=["order_count"],
        filters=[Filter("status_code", "in", [1, 7]), Filter("customers.name", "!=", "x' or 1=1 --")])
    assert "'x'' or 1=1 --'" in plan.sql
    with ReadOnlyDuckDB(shop) as run:
        by_hand = run("select count(*) from sales.orders where status_code in (1, 7)")
        assert run(plan.sql) == by_hand
        # dimensions alone give the distinct values
        kinds = compile_query(model, dimensions=["customers.is_test_account"], order_by=["is_test_account"])
        assert run(kinds.sql) == run("select distinct is_test_account from crm.customers order by 1")


def test_describe_reads_a_dataset_a_metric_and_a_field(model):
    text, read = describe(model, ["orders", "revenue_cents", "customers.name", "nothing"])
    assert "dataset orders (table sales.orders; key: order_id)" in text
    assert "orders.is_cancelled (type not stated) = status_code = 7" in text
    assert "join orders_to_customers: orders.customer_id = customers.customer_id (ManyToOne)" in text
    assert "metric revenue_cents (on order_lines) = SUM(net_price_cents)" in text
    assert "nothing: not in the model" in text
    assert read == {"datasets": ["orders"], "fields": ["customers.name"], "metrics": ["revenue_cents"],
                    "unknown": ["nothing"]}


def test_the_models_own_note_reaches_the_agent(tmp_path):
    # found in a trace: the note at the top of the model was in no message and behind no tool
    path = tmp_path / "noted.yaml"
    path.write_text(MODEL.replace("description: A small shop.",
                                  "description: A small shop.\nai_context: {instructions: Prices are in cents.}"))
    noted = load_model(path)
    assert "note: Prices are in cents." in outline(noted)
    text, read = describe(noted, ["mini_shop"])
    assert "note: Prices are in cents." in text and "orders_to_customers" in text
    assert read["datasets"] == ["orders", "order_lines", "customers"] and read["unknown"] == []


def test_several_queries_at_once_share_one_connection(shop):
    # found in a trace: a model asked for four queries in one turn and three failed as "connection is busy"
    from concurrent.futures import ThreadPoolExecutor

    with ReadOnlyDuckDB(shop) as run:
        with ThreadPoolExecutor(max_workers=8) as pool:
            counts = list(pool.map(lambda _: run.table("select count(*) from sales.order_lines l, sales.orders o", 5)[1][0][0], range(24)))
    assert len(set(counts)) == 1


def test_raw_sql_is_read_for_the_tables_and_fields_it_names(model):
    datasets, fields = tables_read(model, "SELECT name, count(*) FROM crm.customers c JOIN sales.orders USING (customer_id) GROUP BY 1")
    assert datasets == ["orders", "customers"]
    assert "customers.name" in fields and "orders.customer_id" in fields and "orders.order_id" not in fields


def test_the_benchmark_scorer_behaves_as_its_authors_wrote_it():
    assert question_scorer("0.0915", "0.091501")       # numbers, with a small tolerance
    assert not question_scorer("0.0915", "0.0925")
    assert question_scorer("B, A, C", "A, B, C")       # lists, in any order
    assert question_scorer("Not Applicable", "not applicable")
    assert not question_scorer("GlobalCard", "NexPay")


def test_the_last_answer_line_is_the_answer():
    assert extract_answer("I looked.\nAnswer: 42") == "42"
    assert extract_answer("Answer: 1\nmore work\n**Answer:** A, B") == "A, B"
    assert extract_answer("**Answer: NexPay**") == "NexPay"
    assert extract_answer("The fee is\nAnswer:\n[A, B]") == "[A, B]"


def test_a_reply_without_our_prefix_is_read_by_its_last_line():
    # found in traces: told "answer must be just the name", a model replied with just the name
    assert extract_answer("GlobalCard") == "GlobalCard"
    assert extract_answer("I compared the fees.\n\nC:131.20\n") == "C:131.20"
    # an Answer line with nothing after it is an empty answer, which some questions expect
    assert extract_answer("Answer:") == ""
    # nothing at all is no answer
    assert extract_answer("") is None and extract_answer("  \n ") is None


class ShopQuestions(DuckDBAdapter):
    """The mini-shop with one question and a judge, for tests."""

    name = "mini-shop-questions"

    def judge(self, task: Task, answer):
        return Verdict(passed=answer == "300", score=float(answer == "300"), details={"answer": answer})


QUESTION = Task(id="q1", environment="mini-shop-questions", operation="inquire", split="development",
                statement="How many orders are there?\n\nHow to write the answer: a whole number.")


def _agent(model, layer, script, tmp_path):
    note = tmp_path / "notes.md"
    note.write_text("An order with status code 7 is cancelled.", encoding="utf-8")
    return InquireAgent(ScriptedChatModel(script=script), model, "semantic:test", layer=layer, documents=[note])


def test_inquire_through_the_layer_leaves_a_record_of_what_it_used(tmp_path, model, shop):
    script = [
        call("semantic_describe", names=["orders"]),
        call("semantic_query", metrics=["order_count"], dimensions=["order_lines.line_no"]),   # refused
        call("semantic_query", metrics=["order_count"], filters=[{"field": "status_code", "op": ">=", "value": 0}]),
        call("sql", query="select count(*) from sales.orders"),
        say("Both ways agree.\nAnswer: 300"),
    ]
    agent = _agent(model, "compiled", script, tmp_path)
    record = run_inquire(ShopQuestions(shop), QUESTION, agent.setting(), agent, tmp_path / "run")

    assert record.verdict.passed is True and record.verdict.details["answer"] == "300"
    assert record.cost.model_calls == 5 and record.cost.tool_calls == 4
    steps = read_trace(tmp_path / "run" / "trace.jsonl")
    tools = [s for s in steps if s["kind"] == "tool"]
    assert [s["ok"] for s in tools] == [True, False, True, True]
    assert tools[1]["error"].startswith("refused: the model has no join from orders to order_lines")
    assert "count(order_id)" in tools[2]["result"].lower() and "compiled from orders" in tools[2]["result"]
    used = usage(steps)
    assert used["described"] == 1 and used["compiled_queries"] == 1 and used["compiled_refused"] == 1
    assert used["raw_sql"] == 1 and used["metrics"] == ["order_count"]
    assert used["fields_through_layer"] == ["orders.order_id", "orders.status_code"]
    assert json.loads((tmp_path / "run" / "record.json").read_text())["setting"]["brain_use"] == ["push", "pull", "compile"]


def test_the_three_conditions_differ_in_one_thing(tmp_path, model, shop):
    script = [call("sql", query="select count(*) from sales.orders"), say("Answer: 300")]
    agents = {layer: _agent(model, layer, script, tmp_path) for layer in ("none", "read", "compiled")}
    settings = {layer: agent.setting() for layer, agent in agents.items()}
    assert changed(settings["none"], settings["read"]) == ["brain_use"]
    assert changed(settings["read"], settings["compiled"]) == ["brain_use"]

    seen = {}
    for layer, agent in agents.items():
        record = run_inquire(ShopQuestions(shop), QUESTION, settings[layer], agent, tmp_path / layer)
        assert record.verdict.passed is True
        seen[layer] = agent.model.seen[0 if agent.model.seen[0].type == "human" else 1].content
    # the question, the raw schema and the document reach every condition; the outline only two
    for text in seen.values():
        assert "How many orders are there?" in text and "sales.orders, 300 rows" in text
        assert "An order with status code 7 is cancelled." in text
    assert "The semantic model of this database" not in seen["none"]
    assert "orders_to_customers" in seen["read"] and "orders_to_customers" in seen["compiled"]
    # without the layer the run is still watched, so what it read can be compared
    assert usage(read_trace(tmp_path / "none" / "trace.jsonl"))["datasets"] == ["orders"]

    tools = {layer: sorted(t.name for t in agent._tools(None, None, layer)) for layer, agent in agents.items()}
    assert tools == {"none": ["sql"], "read": ["semantic_describe", "sql"],
                     "compiled": ["semantic_describe", "semantic_query", "sql"]}


def test_an_agent_that_gives_no_answer_is_judged_and_not_lost(tmp_path, model, shop):
    agent = _agent(model, "none", [say("")], tmp_path)
    record = run_inquire(ShopQuestions(shop), QUESTION, agent.setting(), agent, tmp_path / "run")
    assert record.verdict.passed is False and record.verdict.details["answer"] is None


def test_dabstep_tasks_are_split_and_the_judge_keeps_the_expected_answer(tmp_path):
    context, tasks = tmp_path / "context", tmp_path / "tasks"
    context.mkdir(), tasks.mkdir()
    (context / "payments.csv").write_text("psp_reference,merchant,eur_amount\n1,A,10.0\n2,A,5.5\n", encoding="utf-8")
    (context / "merchant_data.json").write_text(json.dumps([
        {"merchant": "A", "account_type": "R", "capture_delay": "1", "merchant_category_code": 5812, "acquirer": ["x"]}]))
    (context / "fees.json").write_text(json.dumps([{"ID": 1, "card_scheme": "S", "fixed_amount": 0.1, "rate": 10}]))
    (context / "merchant_category_codes.csv").write_text(",mcc,description\n0,5812,Restaurants\n", encoding="utf-8")
    (context / "acquirer_countries.csv").write_text(",acquirer,country_code\n0,x,NL\n", encoding="utf-8")

    def lines(rows):
        return "\n".join(json.dumps(r) for r in rows) + "\n"

    def row(task_id, answer=""):
        return {"task_id": task_id, "question": f"Question {task_id}?", "guidelines": "A number.",
                "level": "easy", "answer": answer}

    (tasks / "official-dev.jsonl").write_text(lines([row("1", "15.5")]))
    (tasks / "official-all.jsonl").write_text(lines([row(i) for i in ("1", "2", "3", "4")]))
    (tasks / "motherduck-all.jsonl").write_text(lines([row("1", "0"), row("2", "2"), row("3", "A, B"), row("4", "9")]))
    (tasks / "motherduck-split.json").write_text(json.dumps({"train_ids": ["2"]}))
    (tasks / "motherduck-bad_golds.json").write_text(json.dumps({"task_ids": ["4"]}))

    adapter = DabstepAdapter(dabstep.build(context, tmp_path / "d.duckdb"), context, tasks, splits=tmp_path / "splits.json")
    found = {t.id: t for t in adapter.tasks()}
    # the official development question replaces the same id among the 450; the wrong answer is left out
    assert {k: v.split for k, v in found.items()} == {
        "dabstep-dev-1": "development", "dabstep-2": "development", "dabstep-3": "held-out"}
    assert [t.id for t in adapter.tasks("held-out")] == ["dabstep-3"]
    assert "How to write the answer: A number." in found["dabstep-2"].statement

    # no answer fails without the scorer; an empty answer goes to the scorer like any other
    assert adapter.judge(found["dabstep-3"], None).details["reason"] == "no answer"
    assert adapter.judge(found["dabstep-3"], "").passed is False and "reason" not in adapter.judge(found["dabstep-3"], "").details
    right = adapter.judge(found["dabstep-dev-1"], "15.50")
    assert right.passed is True and right.details == {"answer": "15.50", "answer_source": "official"}
    wrong = adapter.judge(found["dabstep-3"], "A")
    assert wrong.passed is False and "A, B" not in json.dumps(wrong.details)


def test_deep_agents_is_one_change_from_the_floor_and_its_subagent_is_metered(tmp_path, model, shop):
    script = [
        call("write_todos", todos=[{"content": "count the orders", "status": "in_progress"}]),
        call("task", description="Count the rows of sales.orders with the sql tool and report the number.",
             subagent_type="general-purpose"),
        call("sql", query="select count(*) from sales.orders"),     # the subagent's turn
        say("There are 300 orders."),                                # the subagent's report
        say("The helper counted them.\nAnswer: 300"),
    ]
    floor = _agent(model, "read", script, tmp_path)
    deep = InquireAgent(ScriptedChatModel(script=script), model, "semantic:test", layer="read",
                        documents=floor.documents, graph="deep")
    assert changed(floor.setting(), deep.setting()) == ["surface.graph"]

    record = run_inquire(ShopQuestions(shop), QUESTION, deep.setting(), deep, tmp_path / "deep")
    assert record.verdict.passed is True
    steps = read_trace(tmp_path / "deep" / "trace.jsonl")
    by_subagent = [s for s in steps if s.get("who") == "subagent"]
    assert [s["kind"] for s in by_subagent] == ["model", "tool", "model"]
    # the subagent's two model calls are on the same meter as the main agent's three
    assert record.cost.model_calls == 5
    assert [s["name"] for s in steps if s["kind"] == "tool" and not s.get("who")] == ["write_todos", "task"]


def test_the_test_set_is_drawn_once_from_held_out_questions_only(tmp_path):
    context, tasks = tmp_path / "context", tmp_path / "tasks"
    context.mkdir(), tasks.mkdir()
    (context / "payments.csv").write_text("psp_reference,merchant,eur_amount\n1,A,10.0\n", encoding="utf-8")
    (context / "merchant_data.json").write_text(json.dumps([
        {"merchant": "A", "account_type": "R", "capture_delay": "1", "merchant_category_code": 5812, "acquirer": ["x"]}]))
    (context / "fees.json").write_text(json.dumps([{"ID": 1, "card_scheme": "S", "fixed_amount": 0.1, "rate": 10}]))
    (context / "merchant_category_codes.csv").write_text(",mcc,description\n0,5812,Restaurants\n", encoding="utf-8")
    (context / "acquirer_countries.csv").write_text(",acquirer,country_code\n0,x,NL\n", encoding="utf-8")
    rows = [{"task_id": str(i), "question": f"Q{i}?", "guidelines": "A number.", "level": "easy" if i % 2 else "hard", "answer": "1"}
            for i in range(1, 21)]
    text = "\n".join(json.dumps(r) for r in rows) + "\n"
    (tasks / "official-dev.jsonl").write_text(json.dumps(rows[0]) + "\n")
    (tasks / "official-all.jsonl").write_text(text)
    (tasks / "motherduck-all.jsonl").write_text(text)
    (tasks / "motherduck-split.json").write_text(json.dumps({"train_ids": ["2", "3"]}))
    (tasks / "motherduck-bad_golds.json").write_text(json.dumps({"task_ids": ["4"]}))
    adapter = DabstepAdapter(dabstep.build(context, tmp_path / "d.duckdb"), context, tasks, splits=tmp_path / "splits.json")

    before = {t.id for t in adapter.tasks("held-out")}
    assert len(before) == 16 and adapter.tasks("test") == []
    drawn = adapter.draw_test(easy=3, hard=2, seed=7)
    test = {t.id: t for t in adapter.tasks("test")}
    assert set(test) == set(drawn["test"]) <= before and len(test) == 5
    assert sorted(t.tags["level"] for t in test.values()) == ["easy"] * 3 + ["hard"] * 2
    # development is untouched, the rest stays held out, and the draw cannot be made again
    assert {t.id for t in adapter.tasks("development")} == {"dabstep-dev-1", "dabstep-2", "dabstep-3"}
    assert {t.id for t in adapter.tasks("held-out")} == before - set(test)
    with pytest.raises(FileExistsError, match="frozen"):
        adapter.draw_test(easy=1, hard=1, seed=8)
    # the same seed gives the same draw
    again = DabstepAdapter(adapter.path, context, tasks, splits=tmp_path / "again.json").draw_test(easy=3, hard=2, seed=7)
    assert again["test"] == drawn["test"]


def test_the_benchmarks_own_verdict_is_used_only_where_it_is_known(tmp_path):
    import duckdb

    context, tasks = tmp_path / "data" / "context", tmp_path / "data" / "tasks"
    context.mkdir(parents=True), tasks.mkdir()
    (context / "payments.csv").write_text("psp_reference,merchant,eur_amount\n1,A,10.0\n", encoding="utf-8")
    (context / "merchant_data.json").write_text(json.dumps([
        {"merchant": "A", "account_type": "R", "capture_delay": "1", "merchant_category_code": 5812, "acquirer": ["x"]}]))
    (context / "fees.json").write_text(json.dumps([{"ID": 1, "card_scheme": "S", "fixed_amount": 0.1, "rate": 10}]))
    (context / "merchant_category_codes.csv").write_text(",mcc,description\n0,5812,Restaurants\n", encoding="utf-8")
    (context / "acquirer_countries.csv").write_text(",acquirer,country_code\n0,x,NL\n", encoding="utf-8")
    row = {"task_id": "7", "question": "Q?", "guidelines": "A number.", "level": "hard", "answer": ""}
    (tasks / "official-dev.jsonl").write_text("")
    (tasks / "official-all.jsonl").write_text(json.dumps(row) + "\n")
    (tasks / "motherduck-all.jsonl").write_text(json.dumps(dict(row, answer="12.5")) + "\n")
    (tasks / "motherduck-split.json").write_text(json.dumps({"train_ids": []}))
    (tasks / "motherduck-bad_golds.json").write_text(json.dumps({"task_ids": []}))
    (tmp_path / "data" / "official").mkdir()
    con = duckdb.connect(str(tmp_path / "data" / "official" / "official.duckdb"))
    con.execute("create table verdicts (task_id varchar, answer varchar, n_right integer, n_wrong integer)")
    con.execute("insert into verdicts values ('7', '12.5', 40, 0), ('7', '12.50001', 0, 3), ('7', '13', 2, 2)")
    con.close()

    adapter = DabstepAdapter(dabstep.build(context, tmp_path / "data" / "d.duckdb"), context, tasks, splits=tmp_path / "s.json")
    task = adapter.tasks()[0]
    assert adapter.official(task, " 12.5 ") is True
    # our judge passes this one, within its tolerance of the inferred answer; the benchmark failed it
    assert adapter.judge(task, "12.50001").passed is True and adapter.official(task, "12.50001") is False
    # an answer nobody gave, an answer scored both ways, and no answer: not known
    assert adapter.official(task, "99") is None and adapter.official(task, "13") is None and adapter.official(task, None) is None


DERIVED = MODEL.replace("relationships:", """  - name: customer_orders
    source: customer_orders
    primary_key: [customer_id]
    nonportable_extensions:
      - vendor_name: brainharness
        data:
          dialect: DUCKDB
          view_sql: |
            select customer_id, count(*) as orders from sales.orders group by 1
    fields:
      - {name: customer_id, expression: {sql: customer_id}}
      - {name: orders, expression: {sql: orders}}
    metrics:
      - {name: busiest, expression: {sql: MAX(orders)}}
relationships:
  - {name: customer_orders_to_customers, from: customer_orders, to: customers, from_columns: [customer_id], to_columns: [customer_id], cardinality: OneToOne}""", 1)


def test_the_layer_can_define_a_dataset_as_a_view_that_is_checked_and_used(tmp_path, shop):
    from brainharness.brain.semantic import check_model, derived_datasets, view_statements

    path = tmp_path / "derived.yaml"
    path.write_text(DERIVED, encoding="utf-8")
    model = load_model(path)
    assert derived_datasets(model) == ["customer_orders"]
    assert view_statements(model)[0].startswith("create or replace temp view customer_orders as")
    assert "customer_orders  (defined in this layer, as a query; raw SQL can name it; key: customer_id)" in outline(model)
    with ReadOnlyDuckDB(shop) as run:  # read-only, and still the view can be created: it is temporary
        for statement in view_statements(model):
            run(statement)
        results = check_model(model, run)
        assert [r for r in results if r.passed is not True] == []
        plan = compile_query(model, metrics=["busiest"])
        assert run(plan.sql) == run("select max(n) from (select count(*) n from sales.orders group by customer_id)")


def test_the_views_exist_only_when_the_layer_is_given_and_their_use_is_counted(tmp_path, shop):
    path = tmp_path / "derived.yaml"
    path.write_text(DERIVED, encoding="utf-8")
    model = load_model(path)
    script = [call("sql", query="select max(orders) from customer_orders"), say("Answer: 1")]
    for layer in ("none", "read"):
        agent = InquireAgent(ScriptedChatModel(script=script), model, "semantic:test", layer=layer)
        record = run_inquire(ShopQuestions(shop), QUESTION, agent.setting(), agent, tmp_path / layer)
        steps = read_trace(tmp_path / layer / "trace.jsonl")
        tool = next(s for s in steps if s["kind"] == "tool")
        used = usage(steps)
        if layer == "none":  # without the layer the view does not exist
            assert tool["ok"] is False and "customer_orders" in tool["error"] and used["raw_sql_on_layer"] == 0
        else:
            assert tool["ok"] is True and used["raw_sql_on_layer"] == 1
        assert record.verdict.details["answer"] == "1"


def test_a_source_that_is_a_query_is_the_portable_form_and_works_the_same(tmp_path, shop):
    # Ossie allows a source to be a query; meaning carried in an extension is not portable
    from brainharness.brain.semantic import check_model, derived_datasets, view_statements

    as_query = DERIVED.replace("""    source: customer_orders
    primary_key: [customer_id]
    nonportable_extensions:
      - vendor_name: brainharness
        data:
          dialect: DUCKDB
          view_sql: |
            select customer_id, count(*) as orders from sales.orders group by 1
""", """    source: select customer_id, count(*) as orders from sales.orders group by 1
    primary_key: [customer_id]
""")
    assert as_query != DERIVED
    path = tmp_path / "query.yaml"
    path.write_text(as_query, encoding="utf-8")
    model = load_model(path)
    assert derived_datasets(model) == ["customer_orders"]
    assert view_statements(model)[0].startswith("create or replace temp view customer_orders as")
    with ReadOnlyDuckDB(shop) as run:
        # checked and compiled from the query itself, with no view installed
        assert [r for r in check_model(model, run) if r.passed is not True] == []
        assert run(compile_query(model, metrics=["busiest"]).sql) == run(
            "select max(n) from (select count(*) n from sales.orders group by customer_id)")
