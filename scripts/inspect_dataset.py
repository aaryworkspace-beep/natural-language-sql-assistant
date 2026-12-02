"""Inspect the downloaded Olist CSV files and create a Markdown report."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
REPORT_PATH = PROJECT_ROOT / "docs" / "dataset_report.md"


def markdown_table(headers: list[str], rows: list[list[object]]) -> list[str]:
    """Return a simple Markdown table with safely rendered values."""
    result = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        result.append("| " + " | ".join(str(value).replace("|", "\\|") for value in row) + " |")
    return result


def conventional_id_key(table_name: str) -> str | None:
    """Return the conventional singular ``*_id`` key implied by an Olist file name."""
    stem = table_name.removeprefix("olist_").removesuffix("_dataset.csv")
    if not stem.endswith("s"):
        return None
    return f"{stem[:-1]}_id"


def find_foreign_keys(
    tables: dict[str, pd.DataFrame], candidate_keys: dict[str, list[str]]
) -> list[tuple[str, str, str, str, int, int]]:
    """Find non-self columns whose observed values are contained in a candidate key."""
    relationships: list[tuple[str, str, str, str, int, int]] = []
    for source_name, source in tables.items():
        for source_column in source.columns:
            values = set(source[source_column].dropna().unique())
            if not values:
                continue
            for target_name, target_columns in candidate_keys.items():
                expected_key = conventional_id_key(target_name)
                for target_column in target_columns:
                    if source_name == target_name and source_column == target_column:
                        continue
                    # Unique business columns can be candidate keys too. Limit
                    # referential inference to each Olist entity's conventional
                    # singular *_id key to avoid false inverse relationships.
                    if target_column != expected_key:
                        continue
                    target_values = set(tables[target_name][target_column].dropna().unique())
                    if values.issubset(target_values):
                        relationships.append(
                            (
                                source_name,
                                source_column,
                                target_name,
                                target_column,
                                len(values),
                                len(values & target_values),
                            )
                        )
    return relationships


def main() -> None:
    """Inspect each CSV and write docs/dataset_report.md."""
    csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {RAW_DATA_DIR}")

    tables = {file.name: pd.read_csv(file, low_memory=False) for file in csv_files}
    candidate_keys = {
        name: [column for column in frame.columns if frame[column].notna().all() and frame[column].is_unique]
        for name, frame in tables.items()
    }
    foreign_keys = find_foreign_keys(tables, candidate_keys)

    report = [
        "# Olist Dataset Inspection Report",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        f"Inspected directory: `{RAW_DATA_DIR.relative_to(PROJECT_ROOT)}`",
        "",
        "## Summary",
        "",
    ]
    report.extend(markdown_table(["File", "Rows", "Columns"], [[name, len(frame), len(frame.columns)] for name, frame in tables.items()]))

    for name, frame in tables.items():
        report.extend(["", f"## {name}", "", f"- Total rows: {len(frame):,}", f"- Total columns: {len(frame.columns)}", f"- Duplicate records: {int(frame.duplicated().sum()):,}", ""])
        report.append("### Columns, data types, and missing values")
        report.append("")
        report.extend(markdown_table(
            ["Column", "Data type", "Missing values", "Missing %"],
            [
                [column, str(frame[column].dtype), int(frame[column].isna().sum()), f"{frame[column].isna().mean() * 100:.2f}%"]
                for column in frame.columns
            ],
        ))
        report.extend(["", "### Potential primary keys", ""])
        if candidate_keys[name]:
            report.extend([f"- `{column}`" for column in candidate_keys[name]])
        else:
            report.append("- No single-column candidate found (a composite key may be required).")

    report.extend(["", "## Potential foreign keys", "", "Potential relationships are inferred when every non-null distinct source value occurs in an Olist entity's conventional singular `*_id` key. They should be validated before modeling.", ""])
    if foreign_keys:
        report.extend(markdown_table(
            ["Source file", "Source column", "Referenced file", "Referenced column", "Distinct source values", "Matched values"],
            [list(relationship) for relationship in foreign_keys],
        ))
    else:
        report.append("No potential foreign keys were inferred.")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Inspected {len(tables)} CSV file(s).")
    print(f"Wrote report: {REPORT_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
