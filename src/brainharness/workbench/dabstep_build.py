"""Build tasks on the DABstep data: write one script that makes a small data product.

DABstep asks questions. These tasks ask for work: one Python script, ``/app/pipeline.py``,
that reads the database and writes one or more tables, a chart, or a data-quality report. Each task is a Harbor task, so the
sandbox is Harbor's container and the judge is a hidden test. The test runs the script from
a clean state and compares what it wrote with a table computed from the data.

These tasks are ours. They are written by the same hands as the semantic layer, on public
data, to exercise the harness on multi-step work before we move to benchmarks whose tasks
and checks are other people's. A number from them is a workbench number and is never mixed
into a benchmark result. No fee task is here: a reference for fees would be our own
reading of the fee rule, and a check is only as good as its reference.

Every reference uses only parts of the semantic model that passed a check against the
data: its keys, its two joins, and its metrics as the manual defines them.
"""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from pathlib import Path

from ..harness.adapters.dabstep import DOCUMENTS, FILES, build_statements

ENVIRONMENT = "dabstep-build"
DATABASE = "/app/data/dabstep.duckdb"
SCRIPT = "pipeline.py"
HUGGING_FACE = "https://huggingface.co/datasets/adyen/DABstep/resolve/main/data/context"
MONTH = "month(date '2023-01-01' + cast(p.day_of_year - 1 as integer))"


@dataclass(frozen=True)
class Output:
    path: str  # under /app
    grain: str  # what one row is, in words
    keys: tuple[str, ...]
    values: tuple[str, ...]
    reference: str  # SQL over the DABstep database that returns the expected table
    kind: str = "table"  # table: a CSV file. chart: a Vega-Lite specification with its data inside
    mark: str = ""  # for a chart
    encoding: tuple[tuple[str, str], ...] = ()  # for a chart: (channel, field)


@dataclass(frozen=True)
class BuildTask:
    id: str
    level: str  # easy, medium, hard
    ask: str
    outputs: tuple[Output, ...]
    details: tuple[str, ...] = ()  # exact terms the ticket has to state, one line each
    uses_fee_rule: bool = False  # the reference relies on the layer's definition of fees


TASKS: tuple[BuildTask, ...] = (
    BuildTask(
        "daily-volume", "easy",
        "Finance wants the payment activity for each day of the year.",
        (Output("out/daily_volume.csv", "one row per day of the year", ("day_of_year",),
                ("payment_count", "total_volume"),
                "select day_of_year, count(*) as payment_count, sum(eur_amount) as total_volume "
                "from payments group by 1"),),
    ),
    BuildTask(
        "merchant-fraud", "easy",
        "Risk wants a fraud scorecard for each merchant. The fraud rate must be the one the "
        "organization defines in its manual.",
        (Output("out/merchant_fraud.csv", "one row per merchant", ("merchant",),
                ("payment_count", "total_volume", "fraud_volume", "fraud_rate"),
                "select merchant, count(*) as payment_count, sum(eur_amount) as total_volume, "
                "sum(case when has_fraudulent_dispute then eur_amount else 0 end) as fraud_volume, "
                "sum(case when has_fraudulent_dispute then eur_amount else 0 end) / sum(eur_amount) as fraud_rate "
                "from payments group by 1"),),
    ),
    BuildTask(
        "category-monthly", "medium",
        "Sales wants payment volume by merchant category and calendar month. A category is "
        "named by its description, not by its code. All payments are from 2023.",
        (Output("out/category_monthly.csv", "one row per category and month (1 to 12)", ("category", "month"),
                ("payment_count", "total_volume"),
                f"select c.description as category, {MONTH} as month, count(*) as payment_count, "
                "sum(p.eur_amount) as total_volume from payments p join merchants m on p.merchant = m.merchant "
                "join merchant_category_codes c on m.merchant_category_code = c.mcc group by 1, 2"),),
    ),
    BuildTask(
        "scheme-mix", "medium",
        "Each merchant wants to see how its volume splits across card schemes, and how much "
        "of each scheme's volume is domestic, as the manual defines domestic.",
        (Output("out/scheme_mix.csv", "one row per merchant and card scheme", ("merchant", "card_scheme"),
                ("total_volume", "share_of_merchant_volume", "domestic_share"),
                "select merchant, card_scheme, sum(eur_amount) as total_volume, "
                "sum(eur_amount) / sum(sum(eur_amount)) over (partition by merchant) as share_of_merchant_volume, "
                "sum(case when issuing_country = acquirer_country then eur_amount else 0 end) / sum(eur_amount) "
                "as domestic_share from payments group by 1, 2"),),
    ),
    BuildTask(
        "account-type-report", "hard",
        "Build a two-step pipeline. Step one is a monthly table for each merchant. Step two is a "
        "quarterly report for each account type, built from the table of step one and the "
        "merchants' account data. Quarter 1 is January to March. The fraud rate is the "
        "organization's own. The top merchant is the one with the largest volume in that "
        "account type and quarter.",
        (Output("out/merchant_month.csv", "one row per merchant and month (1 to 12)", ("merchant", "month"),
                ("payment_count", "total_volume", "fraud_volume"),
                f"select p.merchant, {MONTH} as month, count(*) as payment_count, sum(p.eur_amount) as total_volume, "
                "sum(case when p.has_fraudulent_dispute then p.eur_amount else 0 end) as fraud_volume "
                "from payments p group by 1, 2"),
         Output("out/account_type_quarter.csv", "one row per account type and quarter (1 to 4)",
                ("account_type", "quarter"), ("total_volume", "fraud_rate", "top_merchant"),
                f"with mm as (select p.merchant, m.account_type, cast(ceil({MONTH} / 3.0) as integer) as quarter, "
                "sum(p.eur_amount) as volume, sum(case when p.has_fraudulent_dispute then p.eur_amount else 0 end) as fraud "
                "from payments p join merchants m on p.merchant = m.merchant group by 1, 2, 3) "
                "select account_type, quarter, sum(volume) as total_volume, sum(fraud) / sum(volume) as fraud_rate, "
                "arg_max(merchant, volume) as top_merchant from mm group by 1, 2")),
    ),
    BuildTask(
        "fraud-trend-chart", "medium",
        "Risk wants to see how each merchant's fraud rate moves through the year. Build it in two "
        "steps in the one script: first the monthly table, then a line chart drawn from that table. "
        "The fraud rate is the organization's own.",
        (Output("out/merchant_month_fraud.csv", "one row per merchant and month (1 to 12)", ("merchant", "month"),
                ("total_volume", "fraud_volume", "fraud_rate"),
                f"select p.merchant, {MONTH} as month, sum(p.eur_amount) as total_volume, "
                "sum(case when p.has_fraudulent_dispute then p.eur_amount else 0 end) as fraud_volume, "
                "sum(case when p.has_fraudulent_dispute then p.eur_amount else 0 end) / sum(p.eur_amount) as fraud_rate "
                "from payments p group by 1, 2"),
         Output("out/fraud_trend.vl.json", "one point per merchant and month", ("merchant", "month"), ("fraud_rate",),
                f"select p.merchant, {MONTH} as month, "
                "sum(case when p.has_fraudulent_dispute then p.eur_amount else 0 end) / sum(p.eur_amount) as fraud_rate "
                "from payments p group by 1, 2",
                kind="chart", mark="line", encoding=(("x", "month"), ("y", "fraud_rate"), ("color", "merchant")))),
    ),
    BuildTask(
        "data-quality", "medium",
        "Before anyone builds on this data, we want a data-quality report: a fixed list of checks, "
        "and for each one how many rows fail it. A check that finds nothing still has a row, with 0.",
        (Output("out/quality.csv", "one row per check", ("check",), ("failing_rows",),
                "select 'payments_duplicate_reference' as \"check\", count(*) as failing_rows from payments "
                "where psp_reference in (select psp_reference from payments group by 1 having count(*) > 1) "
                "union all select 'payments_without_merchant_record', count(*) from payments p "
                "where not exists (select 1 from merchants m where m.merchant = p.merchant) "
                "union all select 'merchants_without_payments', count(*) from merchants m "
                "where not exists (select 1 from payments p where p.merchant = m.merchant) "
                "union all select 'merchants_without_category', count(*) from merchants m "
                "where not exists (select 1 from merchant_category_codes c where c.mcc = m.merchant_category_code) "
                "union all select 'payments_missing_email', count(*) from payments where email_address is null "
                "union all select 'payments_nonpositive_amount', count(*) from payments where eur_amount <= 0"),),
        details=(
            "`payments_duplicate_reference`: payments whose reference (`psp_reference`) is shared with another payment.",
            "`payments_without_merchant_record`: payments whose merchant is not in the merchants' account data.",
            "`merchants_without_payments`: merchants in the account data that have no payment.",
            "`merchants_without_category`: merchants whose category code has no entry in the category lookup.",
            "`payments_missing_email`: payments with no email address.",
            "`payments_nonpositive_amount`: payments whose amount is zero or less.",
        ),
    ),
    # Harder tasks: each needs the fees the organization's rules charge on its payments.
    BuildTask(
        "merchant-monthly-fees", "hard",
        "Finance wants to know what each merchant paid in processing fees each month, and how "
        "much that is as a share of its volume. Fees are charged by the organization's fee rules.",
        (Output("out/merchant_monthly_fees.csv", "one row per merchant and month (1 to 12)", ("merchant", "month"),
                ("payment_count", "total_volume", "total_fees", "fee_share"),
                "with v as (select merchant, month(date '2023-01-01' + cast(day_of_year - 1 as integer)) as month, "
                "count(*) as payment_count, sum(eur_amount) as total_volume from payments group by 1, 2), "
                "f as (select merchant, month, sum(fee) as total_fees from payment_fees group by 1, 2) "
                "select v.merchant, v.month, v.payment_count, v.total_volume, coalesce(f.total_fees, 0) as total_fees, "
                "coalesce(f.total_fees, 0) / v.total_volume as fee_share from v left join f using (merchant, month)"),),
        uses_fee_rule=True,
    ),
    BuildTask(
        "scheme-steering", "hard",
        "Sales wants to advise each merchant on card schemes. In two steps in the one script: first, "
        "for each merchant, month and card scheme, the fees the merchant would have paid if all its "
        "payments that month had gone through that scheme; then, for each merchant and month, the "
        "cheapest scheme and what it would have saved against the fees actually paid. Fees are "
        "charged by the organization's fee rules.",
        (Output("out/fees_if_steered.csv", "one row per merchant, month (1 to 12) and card scheme",
                ("merchant", "month", "card_scheme"), ("fees_if_steered",),
                "with s as (select unnest(['GlobalCard', 'NexPay', 'SwiftCharge', 'TransactPlus']) as card_scheme), "
                "m as (select distinct merchant, month from fee_candidates) "
                "select m.merchant, m.month, s.card_scheme, coalesce(sum(c.fee), 0) as fees_if_steered from m cross join s "
                "left join fee_candidates c on c.merchant = m.merchant and c.month = m.month and c.rule_card_scheme = s.card_scheme "
                "and (coalesce(len(c.rule_aci), 0) = 0 or list_contains(c.rule_aci, c.aci)) group by 1, 2, 3"),
         Output("out/cheapest_scheme.csv", "one row per merchant and month (1 to 12)", ("merchant", "month"),
                ("cheapest_scheme", "fees_if_steered", "fees_paid", "saving"),
                "with s as (select unnest(['GlobalCard', 'NexPay', 'SwiftCharge', 'TransactPlus']) as card_scheme), "
                "m as (select distinct merchant, month from fee_candidates), "
                "steered as (select m.merchant, m.month, s.card_scheme, coalesce(sum(c.fee), 0) as fees from m cross join s "
                "left join fee_candidates c on c.merchant = m.merchant and c.month = m.month and c.rule_card_scheme = s.card_scheme "
                "and (coalesce(len(c.rule_aci), 0) = 0 or list_contains(c.rule_aci, c.aci)) group by 1, 2, 3), "
                "paid as (select m.merchant, m.month, coalesce(sum(f.fee), 0) as fees_paid from m "
                "left join payment_fees f using (merchant, month) group by 1, 2) "
                "select s.merchant, s.month, arg_min(s.card_scheme, s.fees) as cheapest_scheme, min(s.fees) as fees_if_steered, "
                "any_value(p.fees_paid) as fees_paid, any_value(p.fees_paid) - min(s.fees) as saving "
                "from steered s join paid p using (merchant, month) group by 1, 2")),
        details=("A scheme with no rule that fits a payment charges nothing on it.",),
        uses_fee_rule=True,
    ),
    BuildTask(
        "fee-dashboard", "hard",
        "The CFO wants one picture of fees through the year. In two steps in the one script: first "
        "the monthly fees of each merchant, then a stacked bar chart drawn from that table, one bar "
        "for each month, stacked by merchant. Fees are charged by the organization's fee rules.",
        (Output("out/monthly_fees.csv", "one row per merchant and month (1 to 12)", ("merchant", "month"), ("total_fees",),
                "select merchant, month, sum(fee) as total_fees from payment_fees group by 1, 2"),
         Output("out/fee_dashboard.vl.json", "one bar segment per merchant and month", ("merchant", "month"), ("total_fees",),
                "select merchant, month, sum(fee) as total_fees from payment_fees group by 1, 2",
                kind="chart", mark="bar", encoding=(("x", "month"), ("y", "total_fees"), ("color", "merchant")))),
        uses_fee_rule=True,
    ),
    BuildTask(
        "fee-rule-coverage", "hard",
        "Before fees are reported, we want to know how well the fee rules cover the payments. Two "
        "data-quality tables: for each merchant, how many of its payments no fee rule applies to; "
        "and the fee rules that apply to no payment at all.",
        (Output("out/unpriced_payments.csv", "one row per merchant that has payments", ("merchant",),
                ("payment_count", "unpriced_payments", "unpriced_share"),
                "select p.merchant, count(*) as payment_count, count(*) filter (where f.psp_reference is null) as unpriced_payments, "
                "count(*) filter (where f.psp_reference is null) / count(*) as unpriced_share from payments p "
                "left join (select distinct psp_reference from payment_fees) f using (psp_reference) group by 1"),
         Output("out/unused_rules.csv", "one row per fee rule that applies to no payment", ("fee_id",), ("card_scheme",),
                "select ID as fee_id, card_scheme from fees where ID not in (select distinct fee_id from payment_fees)")),
        details=("A fee rule applies to a payment when every condition the rule states holds for the payment and its merchant.",),
        uses_fee_rule=True,
    ),
)


def instruction(task: BuildTask) -> str:
    lines = [
        f"Write one Python script, `/app/{SCRIPT}`, that builds the data product described below.",
        "", task.ask, "", "The script must write these files.", "",
    ]
    for o in task.outputs:
        if o.kind == "chart":
            channels = ", ".join(f"{channel} is `{field}`" for channel, field in o.encoding)
            lines.append(
                f"- `/app/{o.path}`: a chart, as a Vega-Lite specification in JSON. The mark is `{o.mark}`; {channels}. "
                f"The data is written into the specification under `data.values`: {o.grain}, "
                f"with the fields {', '.join(o.keys + o.values)}.")
        else:
            lines.append(f"- `/app/{o.path}`: a CSV file with a header row, {o.grain}. Columns: {', '.join(o.keys + o.values)}.")
    if task.details:
        lines += ["", "The exact terms", ""] + [f"- {line}" for line in task.details]
    lines += [
        "", "Rules", "",
        f"- The data is the DuckDB database `{DATABASE}`. Open it read-only.",
        f"- The files it was built from, and the organization's manual (`{DOCUMENTS[0]}`), are in `/app/data/`.",
        "- Use the organization's own definitions. Do not round any number.",
        "- Write a row only where there is at least one payment. A merchant, a category or an account type "
        "with no payments has no row.",
        f"- A check will delete `/app/out`, run `python3 /app/{SCRIPT}`, and read the files. So the script has to "
        "create every output by itself, from a clean state.",
        "- Python 3 with `duckdb` and `pandas` is installed.",
    ]
    return "\n".join(lines) + "\n"


def fee_setup() -> list[str]:
    """The statements that define the fee datasets, from the layer's current version.

    A task that needs fees is checked against this definition: the one the layer holds,
    tested against the development answers. So these tasks test whether an agent reaches
    the organization's definition, and the layer is where that definition lives. That makes
    them a test of the layer's use, not independent evidence that the definition is right.
    """
    from ..brain.semantic import load_model, view_statements
    from ..config import ROOT

    return view_statements(load_model(ROOT / "brains" / "dabstep" / "semantic_model.yaml"))


def reference_script(task: BuildTask) -> str:
    """A script that solves the task with the reference SQL. Harbor's oracle runs it to test the check."""
    lines = ["import json", "import os", "import duckdb", "",
             f'con = duckdb.connect(os.environ.get("BUILD_DB", "{DATABASE}"), read_only=True)',
             'os.makedirs("out", exist_ok=True)']
    if task.uses_fee_rule:
        lines += [f"con.execute({statement!r})" for statement in fee_setup()]
    for o in task.outputs:
        if o.kind == "chart":
            lines += [
                f"cursor = con.execute({o.reference!r})",
                "names = [d[0] for d in cursor.description]",
                "values = [dict(zip(names, row)) for row in cursor.fetchall()]",
                f"chart = {{'$schema': 'https://vega.github.io/schema/vega-lite/v5.json', 'data': {{'values': values}}, "
                f"'mark': {o.mark!r}, 'encoding': {dict((c, {'field': f}) for c, f in o.encoding)!r}}}",
                f"json.dump(chart, open({o.path!r}, 'w'))",
            ]
        else:
            lines.append(f"con.execute({('copy (' + o.reference + ') to ' + repr(o.path) + ' (header, delimiter ' + repr(',') + ')')!r})")
    return "\n".join(lines) + "\n"


def build_script() -> str:
    """The Python that builds the database inside the image, from the files next to it."""
    lines = ["import duckdb", f"con = duckdb.connect({DATABASE!r})"]
    lines += [f"con.execute({statement!r})" for statement in build_statements("/app/data")]
    return "\n".join(lines + ["con.close()"]) + "\n"


def dockerfile(duckdb_version: str) -> str:
    """Harbor's own DABstep image, plus DuckDB and the database built from the same files.

    The build script travels as base64, so that no quote in it meets the shell.
    """
    fetch = " && \\\n    ".join(f'curl -sfL "{HUGGING_FACE}/{name}" -o /app/data/{name}' for name in FILES + DOCUMENTS)
    encoded = base64.b64encode(build_script().encode()).decode()
    return (
        "FROM ghcr.io/laude-institute/t-bench/ubuntu-24-04:20250624\n\nWORKDIR /app\n\n"
        "RUN apt-get update && apt-get install -y python3-pip curl && \\\n"
        f"    pip3 install pandas duckdb=={duckdb_version} --break-system-packages && \\\n"
        "    apt-get clean && rm -rf /var/lib/apt/lists/*\n\n"
        f"RUN mkdir -p /app/data && \\\n    {fetch}\n\n"
        f"RUN echo {encoded} | base64 -d > /tmp/build_db.py && python3 /tmp/build_db.py && rm /tmp/build_db.py\n"
    )


TASK_TOML = '''version = "1.0"

[metadata]
author_name = "brain harness workbench"
difficulty = "{level}"
category = "data-engineering"
tags = ["dabstep-build", "workbench", "{level}"]

[verifier]
timeout_sec = 900.0

[agent]
timeout_sec = 1800.0

[environment]
build_timeout_sec = 900.0
cpus = 1
memory = "4G"
storage = "8G"
'''

TEST_SH = '''#!/bin/bash
# Runs the agent's script from a clean state and compares its outputs with the reference.
mkdir -p /logs/verifier
python3 /tests/check.py || echo 0 > /logs/verifier/reward.txt
exit 0
'''


def write_tasks(out_dir: Path | str, duckdb_version: str | None = None) -> list[Path]:
    """Write every task as a Harbor task folder under ``out_dir``. Returns the folders."""
    import duckdb

    out_dir = Path(out_dir)
    check = Path(__file__).with_name("build_check.py").read_text(encoding="utf-8")
    image = dockerfile(duckdb_version or duckdb.__version__)
    written = []
    for task in TASKS:
        root = out_dir / f"{ENVIRONMENT}-{task.id}"
        for folder in ("environment", "tests", "solution"):
            (root / folder).mkdir(parents=True, exist_ok=True)
        (root / "instruction.md").write_text(instruction(task), encoding="utf-8")
        (root / "task.toml").write_text(TASK_TOML.format(level=task.level), encoding="utf-8")
        (root / "environment" / "Dockerfile").write_text(image, encoding="utf-8")
        (root / "tests" / "check.py").write_text(check, encoding="utf-8")
        (root / "tests" / "test.sh").write_text(TEST_SH, encoding="utf-8")
        (root / "tests" / "spec.json").write_text(json.dumps({
            "script": SCRIPT,
            "setup": fee_setup() if task.uses_fee_rule else [],
            "outputs": [{"path": o.path, "keys": list(o.keys), "values": list(o.values), "reference": o.reference,
                         "kind": o.kind, "mark": o.mark, "encoding": dict(o.encoding)}
                        for o in task.outputs],
        }, indent=2), encoding="utf-8")
        solve = f"#!/bin/bash\ncat > /app/{SCRIPT} <<'PIPELINE'\n{reference_script(task)}PIPELINE\n"
        (root / "solution" / "solve.sh").write_text(solve, encoding="utf-8")
        written.append(root)
    return written
