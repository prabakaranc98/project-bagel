"""The learning loop: the editor admits only checked edits, the improver never sees an expected
answer, and the plan keeps learning and evaluation apart. No network, no model."""

import json

import pytest
from langchain_core.tools import ToolException

from brainharness.brain.semantic import load_model
from brainharness.harness.connect import ReadOnlyDuckDB
from brainharness.harness.eval import Task, Verdict
from brainharness.harness.inquire import InquireAgent
from brainharness.harness.kit import ScriptedChatModel, call, say
from brainharness.harness.learn import BatchRun, LayerEditor, batch_summary, improve, run_detail
from brainharness.harness.learn.loop import plan
from brainharness.harness.runner import run_inquire
from brainharness.workbench import mini_shop
from test_bridge import MODEL, ShopQuestions


@pytest.fixture()
def shop(tmp_path):
    return mini_shop.build(tmp_path / "shop.duckdb", seed=0, n_orders=300)


@pytest.fixture()
def layer(tmp_path):
    path = tmp_path / "layer.yaml"
    path.write_text(MODEL, encoding="utf-8")
    return path


def test_the_editor_admits_a_checked_edit_and_refuses_one_that_breaks_a_check(shop, layer):
    editor = LayerEditor(layer, lambda: ReadOnlyDuckDB(shop))
    assert editor.note("orders.status_code", "Status 7 means cancelled.").startswith("admitted")
    assert "Status 7 means cancelled." in str(editor.model().datasets[0].fields[2].ai_context)
    assert editor.dataset("customer_orders", "Orders per customer.",
                          "select customer_id, count(*) as orders from sales.orders group by 1",
                          ["customer_id"], ["customer_id", "orders"],
                          [{"name": "most_orders", "sql": "MAX(orders)"}]).startswith("admitted")
    before = json.dumps(editor.doc, sort_keys=True, default=str)
    with pytest.raises(ToolException, match="breaks checks"):  # status_code is not a key of orders
        editor.dataset("by_status", "Orders by status.", "select status_code, order_id from sales.orders",
                       ["status_code"], ["status_code", "order_id"])
    with pytest.raises(ToolException, match="must be one SELECT"):
        editor.dataset("bad", "x", "drop table sales.orders", ["a"], ["a"])
    with pytest.raises(ToolException, match="1 to 700 characters"):
        editor.note("model", "x" * 2000)
    assert json.dumps(editor.doc, sort_keys=True, default=str) == before  # a refused edit changes nothing
    assert [e.admitted for e in editor.edits] == [True, True, False]
    saved = editor.save(layer.parent / "next.yaml", "# next\n")
    assert load_model(saved).datasets[-1].name == "customer_orders"


class Expects301(ShopQuestions):
    def judge(self, task, answer):
        return Verdict(passed=answer == "301", score=float(answer == "301"), details={"answer": answer})


def test_the_improver_reads_runs_and_never_an_expected_answer(tmp_path, shop, layer):
    task = Task(id="q1", environment="mini-shop-questions", operation="inquire", split="held-out",
                statement="How many orders are there?\n\nHow to write the answer: a whole number.")
    agent = InquireAgent(ScriptedChatModel(script=[call("sql", query="select count(*) from sales.orders"),
                                                   say("Answer: 300")]), load_model(layer), "semantic:test", layer="read")
    record = run_inquire(Expects301(shop), task, agent.setting(), agent, tmp_path / "run")
    runs = [BatchRun(record, tmp_path / "run" / "trace.jsonl", False)]
    summary, detail = batch_summary(runs), run_detail(runs, "q1")
    assert "1 wrong" in summary and "'300'" in summary and "How many orders" in summary
    assert "select count(*) from sales.orders" in detail
    assert "301" not in summary + detail


def test_one_improver_round_admits_its_edit_and_records_it(tmp_path, shop, layer):
    task = Task(id="q1", environment="mini-shop-questions", operation="inquire", statement="How many orders?")
    agent = InquireAgent(ScriptedChatModel(script=[say("Answer: 300")]), load_model(layer), "semantic:test", layer="read")
    record = run_inquire(Expects301(shop), task, agent.setting(), agent, tmp_path / "run")
    improver = ScriptedChatModel(script=[call("batch"), call("add_note", target="orders", text="Count every order row."),
                                         say("One note added.")])
    editor = LayerEditor(layer, lambda: ReadOnlyDuckDB(shop))
    result = improve(improver, editor, [BatchRun(record, tmp_path / "run" / "trace.jsonl", False)],
                     lambda: ReadOnlyDuckDB(shop), tmp_path / "improve.jsonl")
    assert result["admitted"] == 1 and result["refused"] == 0 and result["model_calls"] == 3


def test_the_plan_keeps_learning_and_evaluation_apart_and_draws_once_the_same_way():
    class Fake:
        def tasks(self):
            return ([Task(id=f"dabstep-{i}", environment="d", operation="inquire", split="held-out") for i in range(100)]
                    + [Task(id=f"dabstep-{i}", environment="d", operation="inquire", split="test") for i in range(100, 140)]
                    + [Task(id=f"dabstep-{i}", environment="d", operation="inquire", split="development") for i in range(140, 150)])
    a, b = plan(Fake(), seed=3, n_batches=3, batch_size=10), plan(Fake(), seed=3, n_batches=3, batch_size=10)
    learning = {t for g in a["learning"] for t in g}
    assert a == b and len(learning) == 30 and len(a["evaluation"]) == 110
    assert not learning & set(a["evaluation"])
    assert all(int(t.split("-")[1]) < 140 for t in learning | set(a["evaluation"]))  # development stays out
