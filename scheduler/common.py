"""Shared CSV helpers. Columns are read by position, so header names may differ."""
import csv


def read_rows(path, min_columns):
    """Return the data rows of a CSV file (header skipped, cells trimmed)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [[c.strip() for c in r] for r in csv.reader(f) if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise ValueError(f"{path}: no data rows")
    for r in rows[1:]:
        if len(r) < min_columns:
            raise ValueError(f"{path}: row {r} needs {min_columns} columns")
    return rows[1:]


def split_list(cell):
    """Split 'A;B' or 'A, B' into ['A', 'B']; 'None' or blank gives []."""
    items = [x.strip() for x in cell.replace(";", ",").split(",")]
    return [x for x in items if x and x.lower() != "none"]
