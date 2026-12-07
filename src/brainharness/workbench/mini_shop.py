"""A small synthetic shop: four tables whose true structure we know because we built it.

It gives us a free, offline place to develop the brain and Discover. ``truths()`` lists
statements that hold by construction, ``falsehoods()`` lists statements that do not, and
``apply_drift()`` changes the database in a known way to exercise self-updating.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import duckdb

from ..brain.schema import Evidence, Statement, StatementType

ENVIRONMENT = "workbench/mini-shop"
STATUS_PLACED, STATUS_SHIPPED, STATUS_CANCELLED = 1, 3, 7

_BUILT = [Evidence(kind="human", ref="built by brainharness.workbench.mini_shop")]


def build(
    path: Path | str,
    seed: int = 0,
    n_customers: int = 200,
    n_products: int = 50,
    n_orders: int = 1000,
) -> Path:
    """Create the database file. The same seed always gives the same data."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    rng = random.Random(seed)
    start = datetime(2026, 1, 1)

    customers = [(i, f"Customer {i}", rng.random() < 0.05) for i in range(1, n_customers + 1)]
    products = [(i, f"Product {i}", rng.randrange(199, 19999)) for i in range(1, n_products + 1)]
    price = {pid: cents for pid, _, cents in products}

    orders, lines = [], []
    for order_id in range(1, n_orders + 1):
        ordered_at = start + timedelta(minutes=rng.randrange(0, 60 * 24 * 300))
        status = rng.choices(
            [STATUS_PLACED, STATUS_SHIPPED, STATUS_CANCELLED], weights=[2, 7, 1]
        )[0]
        cancelled_at = (
            ordered_at + timedelta(hours=rng.randrange(1, 48))
            if status == STATUS_CANCELLED
            else None
        )
        orders.append((order_id, rng.randrange(1, n_customers + 1), status, ordered_at, cancelled_at))
        for line_no in range(1, rng.randrange(1, 5) + 1):
            product_id = rng.randrange(1, n_products + 1)
            quantity = rng.randrange(1, 6)
            lines.append((order_id, line_no, product_id, quantity, quantity * price[product_id]))

    con = duckdb.connect(str(path))
    try:
        con.execute("create schema crm; create schema catalog; create schema sales;")
        con.execute(
            "create table crm.customers (customer_id integer, name varchar, is_test_account boolean)"
        )
        con.execute(
            "create table catalog.products (product_id integer, name varchar, unit_price_cents integer)"
        )
        con.execute(
            "create table sales.orders (order_id integer, customer_id integer, status_code integer, "
            "ordered_at timestamp, cancelled_at timestamp)"
        )
        con.execute(
            "create table sales.order_lines (order_id integer, line_no integer, product_id integer, "
            "quantity integer, net_price_cents integer)"
        )
        # One transaction for all rows. Without it every row is committed separately,
        # which is slow enough to hit a time limit.
        con.execute("begin transaction")
        con.executemany("insert into crm.customers values (?, ?, ?)", customers)
        con.executemany("insert into catalog.products values (?, ?, ?)", products)
        con.executemany("insert into sales.orders values (?, ?, ?, ?, ?)", orders)
        con.executemany("insert into sales.order_lines values (?, ?, ?, ?, ?)", lines)
        con.execute("commit")
    finally:
        con.close()
    return path


def _unique(table: str, columns: str) -> str:
    return f"select {columns} from {table} group by {columns} having count(*) > 1"


def _orphans(child: str, parent: str, key: str) -> str:
    return (
        f"select c.{key} from {child} c left join {parent} p on c.{key} = p.{key} "
        f"where p.{key} is null"
    )


def _statement(id: str, type: StatementType, level: int, text: str, anchors: list[str], check):
    return Statement(
        id=id, type=type, level=level, statement=text, anchors=anchors, check=check,
        evidence=_BUILT, found_by="workbench",
    )


def truths() -> list[Statement]:
    """Statements that hold by construction. Each starts as a candidate."""
    key, rel, attr, rule, metric = (
        StatementType.key, StatementType.relationship, StatementType.attribute,
        StatementType.rule, StatementType.metric,
    )
    return [
        _statement("key.customers", key, 1, "customer_id identifies one customer.",
                   ["crm.customers.customer_id"], _unique("crm.customers", "customer_id")),
        _statement("key.products", key, 1, "product_id identifies one product.",
                   ["catalog.products.product_id"], _unique("catalog.products", "product_id")),
        _statement("key.orders", key, 1, "order_id identifies one order.",
                   ["sales.orders.order_id"], _unique("sales.orders", "order_id")),
        _statement("key.order_lines", key, 1, "order_id with line_no identifies one order line.",
                   ["sales.order_lines.order_id", "sales.order_lines.line_no"],
                   _unique("sales.order_lines", "order_id, line_no")),
        _statement("rel.orders.customers", rel, 2, "Every order belongs to one customer.",
                   ["sales.orders.customer_id", "crm.customers.customer_id"],
                   _orphans("sales.orders", "crm.customers", "customer_id")),
        _statement("rel.order_lines.orders", rel, 2, "Every order line belongs to one order.",
                   ["sales.order_lines.order_id", "sales.orders.order_id"],
                   _orphans("sales.order_lines", "sales.orders", "order_id")),
        _statement("rel.order_lines.products", rel, 2, "Every order line refers to one product.",
                   ["sales.order_lines.product_id", "catalog.products.product_id"],
                   _orphans("sales.order_lines", "catalog.products", "product_id")),
        _statement("attr.orders.status_cancelled", attr, 1,
                   f"status_code {STATUS_CANCELLED} means the order was cancelled, and only then "
                   "is cancelled_at set.",
                   ["sales.orders.status_code", "sales.orders.cancelled_at"],
                   f"select order_id from sales.orders "
                   f"where (status_code = {STATUS_CANCELLED}) <> (cancelled_at is not null)"),
        _statement("rule.order_lines.net_price", rule, 3,
                   "net_price_cents equals quantity times the product's unit_price_cents.",
                   ["sales.order_lines.net_price_cents", "catalog.products.unit_price_cents"],
                   "select l.order_id, l.line_no from sales.order_lines l\n"
                   "join catalog.products p on l.product_id = p.product_id\n"
                   "where l.net_price_cents <> l.quantity * p.unit_price_cents"),
        _statement("rule.order_lines.quantity_positive", rule, 3, "quantity is at least one.",
                   ["sales.order_lines.quantity"],
                   "select order_id, line_no from sales.order_lines where quantity < 1"),
        # A definition with no check. It must stay a candidate and never be delivered.
        _statement("metric.revenue", metric, 2,
                   "Revenue is the sum of net_price_cents over lines of orders that are not "
                   "cancelled and whose customer is not a test account.",
                   ["sales.order_lines.net_price_cents", "sales.orders.status_code",
                    "crm.customers.is_test_account"], None),
    ]


def falsehoods() -> list[Statement]:
    """Statements that are false by construction. Their checks must fail."""
    return [
        _statement("key.order_lines.line_no_alone", StatementType.key, 1,
                   "line_no alone identifies one order line.", ["sales.order_lines.line_no"],
                   _unique("sales.order_lines", "line_no")),
        _statement("rule.orders.none_cancelled", StatementType.rule, 3, "No order is cancelled.",
                   ["sales.orders.status_code"],
                   f"select order_id from sales.orders where status_code = {STATUS_CANCELLED}"),
    ]


DRIFTS = {
    "rename_product_id": "alter table sales.order_lines rename column product_id to sku_id",
    "legacy_customers": "alter table crm.customers rename to customers_legacy",
}


def apply_drift(path: Path | str, kind: str) -> str:
    """Change the database in a known way. Returns the statement that was run."""
    if kind not in DRIFTS:
        raise ValueError(f"unknown drift {kind!r}; choose from {sorted(DRIFTS)}")
    con = duckdb.connect(str(path))
    try:
        con.execute(DRIFTS[kind])
    finally:
        con.close()
    return DRIFTS[kind]
