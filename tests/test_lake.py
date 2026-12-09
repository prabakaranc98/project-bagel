"""The data-lake Discover: files become datasets named after them, with keys and joins found by code."""
from pathlib import Path

from brainharness.harness.discover.lake import lake_layer, view_name


def test_view_names_are_safe_and_unique():
    taken: set[str] = set()
    assert view_name(Path("2024 Fraud-Reports.csv"), taken) == "t_2024_fraud_reports"
    assert view_name(Path("2024 fraud reports.csv"), taken) == "t_2024_fraud_reports_2"


def test_a_lake_becomes_a_layer_with_files_keys_and_joins(tmp_path):
    (tmp_path / "states.csv").write_text("state_id,name\n1,Ohio\n2,Iowa\n3,Utah\n")
    (tmp_path / "reports.csv").write_text("report_id,state_id,amount\n10,1,5\n11,2,7\n12,2,1\n13,3,2\n")
    (tmp_path / "notes.pdf").write_bytes(b"%PDF-1.4")
    doc = lake_layer(tmp_path, "lake", mount="/app/data")
    model = doc["semantic_model"][0] if "semantic_model" in doc else doc
    names = {d["name"]: d for d in model["datasets"]}
    assert set(names) == {"states", "reports"}
    assert names["reports"]["description"].startswith("File /app/data/reports.csv.")
    assert "/app/data/notes.pdf" in model["description"]
    joins = {(r["from"], r["to"]) for r in model.get("relationships", [])}
    assert ("reports", "states") in joins


def test_a_title_line_before_the_header_is_skipped_and_thousands_are_numbers(tmp_path):
    from brainharness.harness.discover.lake import header_row, open_lake
    (tmp_path / "msa.csv").write_text('Metropolitan Areas: Fraud Reports,\n,\nMetropolitan Area,# of Reports\n'
                                      '"Anniston, AL","1,299"\n"Auburn, AL","2,141"\n')
    assert header_row(tmp_path / "msa.csv") == 2
    con, views, _ = open_lake(tmp_path)
    cols = con.execute('describe select * from "msa"').fetchall()
    assert [(c[0], c[1]) for c in cols] == [("Metropolitan Area", "VARCHAR"), ("# of Reports", "BIGINT")]
    assert con.execute('select sum("# of Reports") from "msa"').fetchone()[0] == 3440


def test_a_plain_csv_keeps_its_first_line_as_header(tmp_path):
    from brainharness.harness.discover.lake import header_row
    (tmp_path / "plain.csv").write_text("id,name\n1,a\n2,b\n")
    assert header_row(tmp_path / "plain.csv") == 0


def test_lake_build_writes_the_code_layer_without_calling_a_model(tmp_path):
    from brainharness.cli import main
    lake = tmp_path / "lake"
    lake.mkdir()
    (lake / "states.csv").write_text("state_id,name\n1,Ohio\n2,Iowa\n")
    out = tmp_path / "out"
    assert main(["lake-build", str(lake), str(out)]) == 0
    text = (out / "code.yaml").read_text()
    assert "File /app/data/states.csv." in text and "built.yaml" not in [p.name for p in out.iterdir()]
