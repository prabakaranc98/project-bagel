"""Adapter for DABstep (Adyen and Hugging Face): the smallest of our three scales.

The benchmark ships seven context files: one CSV of payments, two JSON files, two small
CSV lookups, a manual and a readme. ``build`` loads the five data files into one DuckDB
file, as they are, apart from three things said in the code below. The manual and the
readme are documents, and stay as files.

Tasks. The benchmark publishes 450 questions without answers, and 10 development
questions with answers. For the 450 we use answers that MotherDuck's open project inferred
from public submissions. The files sit in ``data/dabstep/tasks/``:

    official-dev.jsonl          10 development questions with the benchmark's own answers
    official-all.jsonl          the 450 questions, no answers
    motherduck-all.jsonl        the same 450 with inferred answers
    motherduck-split.json       26 questions, one per question template
    motherduck-bad_golds.json   5 inferred answers their authors found to be wrong

Development is the 10 official questions and the 26 template questions. The 5 questions
with a wrong answer are left out. Everything else is held out, except a test set: a seeded
draw from the held-out questions, written once to ``tasks/dabstep-splits.json`` as a list
of ids and never drawn again. What remains held out has never been run.

The judge is the benchmark's own scorer (``dabstep_scorer``). An expected answer is read
only inside ``judge`` and is never written to a verdict, a record or a trace.

The benchmark's own verdicts. It publishes every scored submission: for each question the
answer an agent gave and whether the benchmark, with its hidden answers, scored it right.
``data/dabstep/official/official.duckdb`` folds those into one table. ``official`` looks an
answer up there: if a public submission gave the same answer, we know the benchmark's
verdict on it. This matters because our judge, working from inferred answers, passes about
one answer in twenty that the benchmark failed.

The data is CC BY 4.0. It is downloaded by hand into ``data/dabstep/`` and is never
committed.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import duckdb

from ...config import ROOT
from ..eval.primitives import Task, Verdict
from .base import DuckDBAdapter
from .dabstep_scorer import question_scorer

ENVIRONMENT = "dabstep"
FILES = ("payments.csv", "merchant_data.json", "fees.json", "merchant_category_codes.csv", "acquirer_countries.csv")
DOCUMENTS = ("manual.md", "payments-readme.md")
SPLITS = ROOT / "tasks" / "dabstep-splits.json"


def build_statements(context_dir: str) -> list[str]:
    """The SQL that builds the database from the context files in ``context_dir``.

    It is a list of statements so that the same build can run here or inside a task's
    container.
    """
    d = context_dir
    return [
        f"create table payments as select * from read_csv_auto('{d}/payments.csv', header=true)",
        # 1. The merchants' list of acquirers is named in the plural.
        "create table merchants as select merchant, account_type, capture_delay, merchant_category_code, "
        f"acquirer as acquirers from read_json_auto('{d}/merchant_data.json')",
        f"create table fees as select * from read_json_auto('{d}/fees.json')",
        # 2. Both lookup files carry an unnamed row counter as their first column. It is dropped.
        # 3. The category code is text in the lookup and a number everywhere else. It is made a number.
        "create table merchant_category_codes as select cast(mcc as bigint) as mcc, description "
        f"from read_csv_auto('{d}/merchant_category_codes.csv', header=true)",
        "create table acquirer_countries as select acquirer, country_code "
        f"from read_csv_auto('{d}/acquirer_countries.csv', header=true)",
    ]


def build(context_dir: Path | str, path: Path | str) -> Path:
    """Create the DuckDB file from the benchmark's context files."""
    context_dir, path = Path(context_dir), Path(path)
    missing = [f for f in FILES if not (context_dir / f).exists()]
    if missing:
        raise FileNotFoundError(f"missing in {context_dir}: {', '.join(missing)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    con = duckdb.connect(str(path))
    try:
        for statement in build_statements(context_dir.as_posix()):
            con.execute(statement)
    finally:
        con.close()
    return path


class DabstepAdapter(DuckDBAdapter):
    name = ENVIRONMENT

    def __init__(self, path: Path | str, context_dir: Path | str | None = None,
                 tasks_dir: Path | str | None = None, splits: Path | str | None = None):
        super().__init__(path)
        self.context_dir = Path(context_dir) if context_dir else self.path.parent / "context"
        self.tasks_dir = Path(tasks_dir) if tasks_dir else self.path.parent / "tasks"
        self.splits = Path(splits) if splits else SPLITS
        if not self.path.exists():
            build(self.context_dir, self.path)

    def _lines(self, name: str) -> list[dict]:
        path = self.tasks_dir / name
        if not path.exists():
            raise FileNotFoundError(f"{path} is missing; see the top of {Path(__file__).name} for the task files")
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def tasks(self, split: str | None = None) -> list[Task]:
        """The questions, without their answers. ``split`` keeps one split only."""
        def task(row: dict, task_id: str, where: str, source: str) -> Task:
            return Task(
                id=task_id, environment=self.name, operation="inquire", split=where,
                statement=f"{row['question'].strip()}\n\nHow to write the answer: {row['guidelines'].strip()}",
                tags={"level": row["level"], "answer_source": source},
            )

        official = self._lines("official-dev.jsonl")
        out = [task(row, f"dabstep-dev-{row['task_id']}", "development", "official") for row in official]
        taken = {str(row["task_id"]) for row in official}
        development = set(json.loads((self.tasks_dir / "motherduck-split.json").read_text())["train_ids"])
        wrong = {str(i) for i in json.loads((self.tasks_dir / "motherduck-bad_golds.json").read_text())["task_ids"]}
        test = set(json.loads(self.splits.read_text())["test"]) if self.splits.exists() else set()
        for row in self._lines("official-all.jsonl"):
            task_id = str(row["task_id"])
            if task_id in taken or task_id in wrong:
                continue
            where = "development" if task_id in development else "test" if f"dabstep-{task_id}" in test else "held-out"
            out.append(task(row, f"dabstep-{task_id}", where, "inferred"))
        return [t for t in out if split is None or t.split == split]

    def draw_test(self, easy: int, hard: int, seed: int) -> dict:
        """Draw the test set from the held-out questions and write it down. It is drawn once.

        The draw is by level, with a seed, over ids in order, so that it can be repeated
        and checked. The file holds ids only.
        """
        if self.splits.exists():
            raise FileExistsError(f"{self.splits} exists: the test set is frozen and is not drawn again")
        held = sorted(self.tasks("held-out"), key=lambda t: int(t.id.rsplit("-", 1)[-1]))
        rng = random.Random(seed)
        chosen = []
        for level, n in (("easy", easy), ("hard", hard)):
            ids = [t.id for t in held if t.tags["level"] == level]
            chosen += sorted(rng.sample(ids, n), key=lambda i: int(i.rsplit("-", 1)[-1]))
        drawn = {"environment": self.name, "seed": seed, "easy": easy, "hard": hard,
                 "from_held_out": len(held), "test": chosen}
        self.splits.parent.mkdir(parents=True, exist_ok=True)
        self.splits.write_text(json.dumps(drawn, indent=1) + "\n", encoding="utf-8")
        return drawn

    def _expected(self, task: Task) -> str:
        """The expected answer. Only ``judge`` may call this."""
        if task.id.startswith("dabstep-dev-"):
            name, task_id = "official-dev.jsonl", task.id.removeprefix("dabstep-dev-")
        else:
            name, task_id = "motherduck-all.jsonl", task.id.removeprefix("dabstep-")
        for row in self._lines(name):
            if str(row["task_id"]) == task_id:
                return str(row["answer"])
        raise KeyError(f"no expected answer for {task.id}")

    def _official_table(self) -> dict:
        if not hasattr(self, "_official"):
            path = self.tasks_dir.parent / "official" / "official.duckdb"
            self._official = {}
            if path.exists():
                con = duckdb.connect(str(path), read_only=True)
                try:
                    self._official = {(t, a): (r, w) for t, a, r, w in
                                      con.execute("select task_id, answer, n_right, n_wrong from verdicts").fetchall()}
                finally:
                    con.close()
        return self._official

    def official(self, task: Task, answer: str | None) -> bool | None:
        """The benchmark's own verdict on this answer, or None when it is not known.

        Known means: a public scored submission gave the same answer to the same question,
        read the way the scorer first reads it (stripped, lower case), and every such
        submission got the same score.
        """
        if answer is None or task.id.startswith("dabstep-dev-"):
            return None
        seen = self._official_table().get((task.id.removeprefix("dabstep-"), answer.strip().lower()))
        if seen is None or (seen[0] and seen[1]):
            return None
        return bool(seen[0])

    def judge(self, task: Task, answer: str | None) -> Verdict:
        """The benchmark's scorer on one answer. The expected answer stays in here."""
        details = {"answer": answer, "answer_source": task.tags.get("answer_source", "")}
        if answer is None:  # an empty answer is still an answer: a few questions expect one
            return Verdict(passed=False, score=0.0, details={**details, "reason": "no answer"})
        passed = bool(question_scorer(answer, self._expected(task)))
        return Verdict(passed=passed, score=float(passed), details=details)

    def documents(self) -> list[Path]:
        """The benchmark's own documents, which an agent or a person may read."""
        return [self.context_dir / name for name in DOCUMENTS if (self.context_dir / name).exists()]
