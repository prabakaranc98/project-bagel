"""Discover a data lake of files as a semantic layer, by code and with no model.

A lake has no database: it is a folder of CSV and other files. We open each CSV as a DuckDB view
named after the file, then run the same mechanical Discover we use on a database
(`estate.discover_layer`): row counts, a key where one stands out, and the joins that hold for most
rows. Each dataset's description names its file, so an agent can go from the layer to the data.
Files DuckDB cannot read as a table (PDFs, HTML, geopackages) are listed in the model's notes, not
dropped silently. Used for KramaBench, where each domain is one lake.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import duckdb

from .estate import discover_layer

TABLE_SUFFIXES = {".csv", ".tsv", ".parquet"}
SCAN_ROWS = 25


def header_row(path: Path) -> int:
    """How many lines come before the header. Published CSVs often open with a title line and a blank
    line; the header is the first row whose cells are all filled and whose next row has as many cells.
    Found on KramaBench's FTC data book: reading the title as the header left two meaningless columns."""
    try:
        with path.open(newline="", encoding="utf-8", errors="replace") as handle:
            rows = [row for _, row in zip(range(SCAN_ROWS), csv.reader(handle))]
    except (OSError, csv.Error):
        return 0
    for i, row in enumerate(rows[:-1]):
        cells = [c.strip() for c in row]
        if len(cells) >= 2 and all(cells) and len(rows[i + 1]) == len(row):
            return i
    return 0


def reader_sql(path: Path) -> str:
    """The DuckDB expression that reads one file as a table: past any preamble, with thousands
    separators parsed as numbers. Discovery and the conformance check use this one function."""
    literal = str(path).replace("'", "''")
    if path.suffix.lower() == ".parquet":
        return f"read_parquet('{literal}')"
    skip = header_row(path)
    return (f"read_csv('{literal}', skip={skip}, header=true, thousands=',', "
            f"ignore_errors=true, sample_size=-1)")


def reading_recipe(path: Path) -> str:
    """How an agent should read the file, in pandas terms, when it is not a plain CSV."""
    skip = header_row(path) if path.suffix.lower() != ".parquet" else 0
    return f"Read with pandas.read_csv(path, skiprows={skip}, thousands=','). " if skip else ""


def view_name(path: Path, taken: set[str]) -> str:
    """A SQL-safe, unique name for a file: lower case, words joined by underscores."""
    base = re.sub(r"[^0-9a-zA-Z]+", "_", path.stem).strip("_").lower() or "file"
    if base[0].isdigit():
        base = f"t_{base}"
    name, k = base, 2
    while name in taken:
        name, k = f"{base}_{k}", k + 1
    taken.add(name)
    return name


def open_lake(data_dir: Path) -> tuple[duckdb.DuckDBPyConnection, dict[str, Path], list[Path]]:
    """One in-memory DuckDB with a view per readable file. Returns the connection, view -> file, and
    the files left out (not tabular, or unreadable)."""
    con = duckdb.connect()
    views: dict[str, Path] = {}
    skipped: list[Path] = []
    taken: set[str] = set()
    for path in sorted(p for p in data_dir.rglob("*") if p.is_file()):
        if path.suffix.lower() not in TABLE_SUFFIXES:
            skipped.append(path)
            continue
        name = view_name(path, taken)
        try:
            con.execute(f"create view \"{name}\" as select * from {reader_sql(path)}")
            con.execute(f"select * from \"{name}\" limit 1").fetchall()
            views[name] = path
        except duckdb.Error:
            taken.discard(name)
            skipped.append(path)
    return con, views, skipped


def lake_layer(data_dir: Path | str, name: str, mount: str = "/app/data") -> dict:
    """The lake's layer as an Ossie document. ``mount`` is where the agent will find the files."""
    data_dir = Path(data_dir)
    con, views, skipped = open_lake(data_dir)
    doc = discover_layer(lambda q: con.execute(q).fetchall(), name)
    model = doc["semantic_model"][0] if "semantic_model" in doc else doc
    for ds in model.get("datasets", []):
        path = views.get(ds["name"])
        if path is not None:
            where = f"{mount}/{path.relative_to(data_dir).as_posix()}"
            ds["description"] = f"File {where}. " + reading_recipe(path) + (ds.get("description") or "")
    if skipped:
        listing = ", ".join(f"{mount}/{p.relative_to(data_dir).as_posix()}" for p in skipped[:60])
        more = f" and {len(skipped) - 60} more" if len(skipped) > 60 else ""
        note = f"Files in the lake that are not tables here (read them directly): {listing}{more}."
        model["description"] = (model.get("description") or "") + " " + note
    con.close()
    return doc
