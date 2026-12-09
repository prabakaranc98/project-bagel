"""Rule 23's check on one layer: load, validate, convert. No network, no dbt, no model calls.

Apache's validator, dbt and MetricFlow are replaced by a stub that answers as they do; the
real runs are made by hand with ``bh layer-check``.
"""

import json
from pathlib import Path

import duckdb
import pytest
import yaml

from brainharness.cli import main
from brainharness.harness import layer_check as lc
from brainharness.harness.bridge.dbt_yaml import SEMANTIC_FILE, SPINE_FILE

LAYER = """
version: "0.3.0.dev0"
name: lake
datasets:
  - name: states
    source: main.states
    primary_key: [state_id]
    fields:
      - {name: state_id, expression: {sql: state_id}}
      - {name: name, expression: {sql: name}, datatype: String}
  - name: t_2024_fraud_reports
    source: main.t_2024_fraud_reports
    fields:
      - {name: state_id, expression: {sql: state_id}}
      - {name: reported_on, expression: {sql: reported_on}, datatype: Date}
      - {name: amount, expression: {sql: amount}}
    metrics:
      - {name: total_amount, expression: {sql: "SUM(amount)"}}
"""

VALIDATOR_PASSED = """Validation PASSED: layer.yaml
Portability report:
  Fields: 5, by most portable form: OSSIE_SQL_2026 5, ANSI_SQL 0, other 0
  Metrics: 1, by most portable form: OSSIE_SQL_2026 1, ANSI_SQL 0, other 0
  nonportable_extensions: none
"""

VALIDATOR_FAILED = """  [Scope] Warning: Metric 'a.m' in model 'bad' uses qualified reference(s) a.x
\nValidation FAILED with 3 error(s):\n
  [Unique] Duplicate field name 'x' in dataset 'a'
  [Reference] Relationship 'r' in model 'bad' references unknown dataset 'nowhere'
  [Unique] Duplicate field name 'y' in dataset 'a'
Portability report:
  Fields: 2, by most portable form: OSSIE_SQL_2026 1, ANSI_SQL 1, other 0
  Metrics: 1, by most portable form: OSSIE_SQL_2026 1, ANSI_SQL 0, other 0
  nonportable_extensions: 2 entries, 3.1% of the document
"""

MF_OK = ("\x1b[32m⠋ Building manifest from dbt project root✔ Successfully parsed manifest\n"
         "✔ 🎉 Successfully validated the semantics of built manifest (ERRORS: 0, FUTURE_ERRORS: 0, WARNINGS: 1)\n"
         "• WARNING: semantic model `states` has no measures\n")
MF_ERRORS = ("✖ Breaking issues found when checking semantics of built manifest (ERRORS: 3, FUTURE_ERRORS: 0, WARNINGS: 0)\n"
             "• ERROR: No metrics present in the model.\n"
             "• ERROR: with semantic model `a` - dimension `x1` is reserved\n"
             "• ERROR: with semantic model `b` - dimension `y22` is reserved\n")
DBT_FAILED = ("\x1b[0m19:54:53  Running with dbt=1.10.11\n"
              "\x1b[0m19:54:53  Invalid name `t` - names may only contain lower case letters\n"
              "\x1b[0m19:54:53  Invalid name `k` - names may only contain lower case letters\n"
              "\x1b[0m19:54:53  Encountered an error:\nParsing Error\n  Semantic Manifest validation failed.\n")


class Stub:
    """Answers for the outside tools, by what the command runs. Keeps every call and what it saw."""

    def __init__(self, validator=(0, VALIDATOR_PASSED), parse=(0, "Done."), mf=(0, MF_OK)):
        self.answers = {"validate.py": validator, "parse": parse, "validate-configs": mf}
        self.calls = []
        self.seen = {}

    def __call__(self, cmd, cwd, env):
        self.calls.append((cmd, Path(cwd), dict(env)))
        for word, answer in self.answers.items():
            if any(word in part for part in cmd):
                if word == "parse":  # what dbt would read: the project as the check left it
                    self.seen["models"] = sorted(p.name for p in (Path(cwd) / "models").glob("*.sql"))
                    self.seen["semantic"] = yaml.safe_load((Path(cwd) / "models" / lc.EMIT_DIR / SEMANTIC_FILE).read_text())
                    self.seen["spine"] = (Path(cwd) / "models" / lc.EMIT_DIR / SPINE_FILE).exists()
                    self.seen["profiles"] = yaml.safe_load((Path(cwd) / "profiles.yml").read_text())
                    self.seen["project"] = yaml.safe_load((Path(cwd) / "dbt_project.yml").read_text())
                return answer
        raise AssertionError(f"unexpected command {cmd}")


@pytest.fixture()
def layer(tmp_path):
    path = tmp_path / "layer.yaml"
    path.write_text(LAYER, encoding="utf-8")
    return path


@pytest.fixture()
def lake(tmp_path):
    root = tmp_path / "lake"
    (root / "sub").mkdir(parents=True)
    (root / "states.csv").write_text("state_id,name\n1,Ohio\n2,Iowa\n")
    (root / "sub" / "2024 Fraud-Reports.csv").write_text("state_id,reported_on,amount\n1,2024-01-02,5\n2,2024-02-03,7\n")
    (root / "notes.pdf").write_bytes(b"%PDF-1.4")
    return root


@pytest.fixture()
def ossie(tmp_path):
    root = tmp_path / "ossie"
    (root / "validation").mkdir(parents=True)
    (root / lc.VALIDATOR).write_text("# stands in for Apache's validator\n")
    return root


# ---------------------------------------------------------------- reading the tools' output


def test_the_validators_verdict_errors_warnings_and_portability_are_read():
    ok = lc.read_validator(0, VALIDATOR_PASSED)
    assert ok["verdict"] == "PASSED" and ok["errors"] == 0 and ok["warnings"] == 0
    assert ok["portability"]["fields"] == {"total": 5, "OSSIE_SQL_2026": 5, "ANSI_SQL": 0, "other": 0}
    assert ok["nonportable_extensions"] == 0
    bad = lc.read_validator(1, VALIDATOR_FAILED)
    assert bad["verdict"] == "FAILED" and bad["errors"] == 3 and bad["warnings"] == 1
    assert bad["errors_by_kind"] == {"Unique": 2, "Reference": 1}
    assert bad["portability"]["fields"]["ANSI_SQL"] == 1 and bad["nonportable_extensions"] == 2


def test_a_validator_that_cannot_read_the_file_is_a_failure():
    out = lc.read_validator(1, "Error: Invalid YAML: input is too deeply nested to parse\n")
    assert out["verdict"] == "FAILED" and out["errors"] == 1


def test_metricflow_counts_and_kinds_are_read_with_names_blanked():
    ok = lc.read_metricflow(0, MF_OK)
    assert ok["ran"] and (ok["errors"], ok["future_errors"], ok["warnings"]) == (0, 0, 1)
    bad = lc.read_metricflow(1, MF_ERRORS)
    assert bad["errors"] == 3
    assert bad["by_kind"] == {"ERROR: No metrics present in the model.": 1,
                              "ERROR: with semantic model … - dimension … is reserved": 2}
    crashed = lc.read_metricflow(1, "✖ Exception found when parsing manifest (Unable to load the semantic manifest.)")
    assert not crashed["ran"] and "Unable to load" in crashed["problem"]


def test_dbt_parse_errors_are_read_without_colours_or_clock_times():
    out = lc.read_dbt_parse(2, DBT_FAILED)
    assert not out["ok"]
    assert out["by_kind"]["Invalid name … - names may only contain lower case letters"] == 2
    assert "Semantic Manifest validation failed." in out["error_lines"]
    assert not any("Running with" in line or "\x1b" in line for line in out["error_lines"])


# ---------------------------------------------------------------- the lake wrapper


def test_the_lake_wrapper_has_one_model_per_table_file_named_as_the_lake_names_its_views(lake, tmp_path):
    info = lc.lake_project(lake, tmp_path / "p")
    models = tmp_path / "p" / "models"
    assert sorted(p.name for p in models.glob("*.sql")) == ["states.sql", "t_2024_fraud_reports.sql"]
    assert info["models"] == 2 and info["files_left_out"] == [str((lake / "notes.pdf").resolve())]
    sql = (models / "t_2024_fraud_reports.sql").read_text()
    assert sql.strip() == (f"select * from read_csv('{(lake / 'sub' / '2024 Fraud-Reports.csv').resolve()}', skip=0, header=true, thousands=',', "
                           "ignore_errors=true, sample_size=-1)")
    project = yaml.safe_load((tmp_path / "p" / "dbt_project.yml").read_text())
    assert project["profile"] == lc.LAKE_PROJECT and project["model-paths"] == ["models"]
    profile = yaml.safe_load((tmp_path / "p" / "profiles.yml").read_text())
    assert profile[lc.LAKE_PROJECT]["outputs"]["dev"]["type"] == "duckdb"


def test_the_wrappers_models_read_the_same_columns_as_the_lakes_views(lake, tmp_path):
    from brainharness.harness.discover.lake import open_lake

    con, views, _ = open_lake(lake.resolve())
    for name, path in views.items():
        assert con.execute(f'describe "{name}"').fetchall() == duckdb.sql(f"describe {lc.lake_sql(path)}").fetchall()
    con.close()


def test_a_quote_in_a_file_name_is_escaped_and_parquet_is_read_as_parquet():
    assert lc.lake_sql(Path("/d/it's.csv")).startswith("select * from read_csv('/d/it''s.csv'")
    assert lc.lake_sql(Path("/d/x.parquet")) == "select * from read_parquet('/d/x.parquet')"


def test_a_folder_with_no_table_is_refused(tmp_path):
    (tmp_path / "empty").mkdir()
    with pytest.raises(ValueError):
        lc.lake_project(tmp_path / "empty", tmp_path / "p")
    with pytest.raises(FileNotFoundError):
        lc.lake_project(tmp_path / "missing", tmp_path / "p")


# ---------------------------------------------------------------- the steps


def test_a_layer_that_passes_all_three_steps_is_a_semantic_layer(layer, lake, ossie):
    stub = Stub()
    check = lc.check_layer(layer, lake=lake, run=stub, ossie=ossie)
    assert [s.status for s in check.steps] == [lc.PASS] * 3 and check.verdict == "semantic layer"
    assert check.steps[0].details == {"datasets": 2, "fields": 5, "metrics": 1, "relationships": 0}
    # dbt saw the lake's models, the emitted semantic models and the time spine
    assert stub.seen["models"] == ["states.sql", "t_2024_fraud_reports.sql"]
    assert {sm["name"] for sm in stub.seen["semantic"]["semantic_models"]} == {"states", "t_2024_fraud_reports"}
    assert stub.seen["spine"]
    emit = check.steps[2].details["emit"]
    assert emit["row_count_metrics"] == 1 and emit["layer_metrics"] == 1
    # the outside tools ran where and how rule 23 says
    validate, parse, mf = stub.calls
    assert validate[0][:3] == ["uv", "run", "--no-project"] and validate[1] == ossie and validate[0][-1] == str(layer.resolve())
    assert parse[0][:len(lc.DBT_TOOLS)] == lc.DBT_TOOLS and parse[0][-3:] == ["dbt", "parse", "--no-partial-parse"]
    assert mf[0][-4:] == ["mf", "validate-configs", "--skip-dw", "--show-all"]
    assert parse[2]["DBT_PROFILES_DIR"] == str(parse[1]) and not parse[1].exists()  # a temporary folder, removed


def test_without_a_project_or_a_lake_conversion_is_not_run_and_the_layer_is_a_draft(layer, ossie):
    stub = Stub()
    check = lc.check_layer(layer, run=stub, ossie=ossie)
    assert check.steps[2].status == lc.NOT_RUN and check.verdict == "draft"
    assert len(stub.calls) == 1  # the validator only


def test_a_validator_failure_makes_a_draft_and_says_why(layer, lake, ossie):
    check = lc.check_layer(layer, lake=lake, run=Stub(validator=(1, VALIDATOR_FAILED)), ossie=ossie)
    step = check.steps[1]
    assert step.status == lc.FAIL and check.verdict == "draft"
    assert "FAILED; 3 errors, 1 warnings" in step.summary and "Unique 2" in step.notes[0]


def test_a_missing_validator_or_a_tool_that_cannot_start_is_not_run_never_passed(layer, lake, tmp_path):
    assert lc.check_validate(layer, Stub(), ossie=tmp_path / "nowhere").status == lc.NOT_RUN
    stub = Stub(parse=(lc.NOT_STARTED, "could not start uv"))
    assert lc.check_convert(layer, lake=lake, run=stub).status == lc.NOT_RUN


def test_metricflow_errors_fail_the_conversion_and_dbt_errors_stop_before_metricflow(layer, lake):
    step = lc.check_convert(layer, lake=lake, run=Stub(mf=(1, MF_ERRORS)))
    assert step.status == lc.FAIL and "3 errors" in step.summary
    assert step.details["metricflow"]["by_kind"]["ERROR: No metrics present in the model."] == 1
    stub = Stub(parse=(2, DBT_FAILED))
    step = lc.check_convert(layer, lake=lake, run=stub)
    assert step.status == lc.FAIL and "dbt parse FAILED" in step.summary
    assert not any("validate-configs" in c[0] for c in stub.calls)


def test_a_layer_that_does_not_load_fails_the_first_step(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("version: '0.3.0.dev0'\nname: bad\ndatasets: [{name: a}]\n", encoding="utf-8")
    step = lc.check_load(bad)
    assert step.status == lc.FAIL and "refuses it" in step.summary


def test_a_project_is_copied_without_its_build_and_never_written(layer, tmp_path):
    project = tmp_path / "proj"
    (project / "src").mkdir(parents=True)
    (project / "target").mkdir()
    (project / "dbt_project.yml").write_text("name: shop\nprofile: shop\nmodel-paths: [src]\n")
    for name in ("states", "t_2024_fraud_reports"):
        (project / "src" / f"{name}.sql").write_text("select 1 as x\n")
    (project / "shop.duckdb").write_bytes(b"x")
    before = sorted(p.relative_to(project) for p in project.rglob("*"))
    seen = {}

    def run(cmd, cwd, env):
        if "parse" in cmd:
            seen["files"] = sorted(str(p.relative_to(cwd)) for p in Path(cwd).rglob("*") if p.is_file())
            seen["profiles"] = yaml.safe_load((Path(cwd) / "profiles.yml").read_text())
            return 0, "Done."
        return 0, MF_OK

    step = lc.check_convert(layer, project=project, run=run)
    assert step.status == lc.PASS
    assert sorted(p.relative_to(project) for p in project.rglob("*")) == before
    assert f"src/{lc.EMIT_DIR}/{SEMANTIC_FILE}" in seen["files"]
    assert not any(f.startswith("target") or f.endswith(".duckdb") for f in seen["files"])
    assert seen["profiles"]["shop"]["outputs"]["dev"]["type"] == "duckdb"  # written: the project had none
    assert step.details["project"]["profile_written"]


def test_a_missing_project_is_not_run(layer, tmp_path):
    assert lc.check_convert(layer, project=tmp_path / "nowhere", run=Stub()).status == lc.NOT_RUN


# ---------------------------------------------------------------- the command


def test_the_command_prints_each_step_writes_json_and_exits_by_the_verdict(layer, lake, ossie, tmp_path, capsys,
                                                                            monkeypatch):
    monkeypatch.setattr(lc, "run_command", Stub())
    monkeypatch.setattr(lc, "OSSIE", ossie)
    out = tmp_path / "check.json"
    assert main(["layer-check", str(layer), "--lake", str(lake), "--json", str(out)]) == 0
    text = capsys.readouterr().out
    for line in ("1 LOAD      PASS", "2 VALIDATE  PASS", "3 CONVERT   PASS", "verdict: semantic layer"):
        assert line in text
    saved = json.loads(out.read_text())
    assert saved["verdict"] == "semantic layer" and [s["name"] for s in saved["steps"]] == list(lc.STEPS)

    assert main(["layer-check", str(layer)]) == 1
    text = capsys.readouterr().out
    assert "3 CONVERT   NOT RUN" in text and "verdict: draft (rule 23): 3 CONVERT not run" in text


def test_the_command_takes_a_project_or_a_lake_not_both(layer, tmp_path):
    with pytest.raises(SystemExit):
        main(["layer-check", str(layer), "--project", str(tmp_path), "--lake", str(tmp_path)])


def test_a_missing_layer_file_is_a_usage_error_not_a_draft(tmp_path, capsys):
    assert main(["layer-check", str(tmp_path / "nowhere.yaml")]) == 2
    assert "no layer file" in capsys.readouterr().out
