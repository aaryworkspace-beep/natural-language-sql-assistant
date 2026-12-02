"""Profile the downloaded Indian e-commerce CSVs without changing them."""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "indian" / "raw"
REPORT = ROOT / "docs" / "indian_dataset_report.md"


def cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def table(headers: list[str], rows: list[list[object]]) -> list[str]:
    return ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"] + [
        "| " + " | ".join(cell(value) for value in row) + " |" for row in rows
    ]


def main() -> None:
    files = sorted(p for p in RAW.rglob("*") if p.is_file() and p.suffix.lower() == ".csv")
    if not files:
        raise FileNotFoundError(f"No CSV files found in {RAW}")
    frames = {str(p.relative_to(RAW)): pd.read_csv(p, low_memory=False) for p in files}
    report = ["# Indian E-Commerce Dataset Inspection Report", "", f"Generated: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC}", "", "Source: [Kaggle dataset](https://www.kaggle.com/datasets/jatinkhandelwal112/indian-e-commerce-sales-analytics-dataset); KaggleHub handle `jatinkhandelwal112/indian-e-commerce-sales-analytics-dataset`.", "", "Pandas inferred types are reported as read; date and time strings were not parsed. Default Pandas missing-value detection applies. Candidate keys and relationships are observations, not declared constraints.", "", "## Files", ""]
    report += table(["File", "Size (bytes)", "Rows", "Columns", "Duplicate rows"], [[str(p.relative_to(RAW)), p.stat().st_size, len(frames[str(p.relative_to(RAW))]), len(frames[str(p.relative_to(RAW))].columns), int(frames[str(p.relative_to(RAW))].duplicated().sum())] for p in files])
    for name, frame in frames.items():
        report += ["", f"## {name}", "", "| Column | Pandas dtype | Missing | Missing % | Distinct non-null |", "| --- | --- | ---: | ---: | ---: |"]
        for col in frame.columns:
            s = frame[col]
            report.append(f"| {cell(col)} | {s.dtype} | {s.isna().sum():,} | {s.isna().mean() * 100:.2f}% | {s.nunique():,} |")
        candidates = [c for c in frame if frame[c].notna().all() and frame[c].is_unique]
        report += ["", "Single-column uniqueness candidates: " + (", ".join(f"`{c}`" for c in candidates) if candidates else "none") + ". Uniqueness alone does not establish a primary key."]
    report += ["", "## Candidate keys and relationships", "", "The following ID fields were checked by name and value. Counts refer to rows, not just distinct IDs. These relationships are inferred and require domain confirmation.", ""]
    relationships = [("sales.csv", "Customer_ID", "customers.csv", "Customer_ID"), ("sales.csv", "Product_ID", "products.csv", "Product_ID")]
    rel_rows = []
    for source, col, target, target_col in relationships:
        if source not in frames or target not in frames or col not in frames[source] or target_col not in frames[target]:
            rel_rows.append([f"{source}.{col}", f"{target}.{target_col}", "not available", "not available", "not available"])
            continue
        s, t = frames[source][col], frames[target][target_col]
        rel_rows.append([f"{source}.{col}", f"{target}.{target_col}", int(s.isna().sum()), int((s.notna() & ~s.isin(t.dropna())).sum()), "yes" if t.notna().all() and t.is_unique else "no"])
    report += table(["Source", "Candidate parent", "Null source rows", "Unmatched source rows", "Parent unique and non-null"], rel_rows)
    for name, col in [("customers.csv", "Customer_ID"), ("products.csv", "Product_ID"), ("sales.csv", "Order_ID")]:
        if name in frames and col in frames[name]:
            s = frames[name][col]
            report += ["", f"- `{name}.{col}`: {int(s.isna().sum()):,} missing values; {int(s.duplicated().sum()):,} duplicate values; {'a candidate primary key' if s.notna().all() and s.is_unique else 'not a single-column primary key' }."]
    report += ["", "## Cities, states, payment methods and currency", "", "The following counts describe values present in the source, without geographic validation. No separate currency field or currency unit is established by the CSV headers; monetary values alone do not prove a currency."]
    for name, frame in frames.items():
        for column in frame:
            normalized = column.casefold().replace("_", " ")
            if normalized in {"city", "state", "payment mode", "payment method", "currency"}:
                counts = frame[column].value_counts(dropna=False)
                report += ["", f"### {name}: {column}", "", f"Distinct non-null values: {frame[column].nunique():,}.", ""]
                report += table(["Value", "Rows"], [["(missing)" if pd.isna(k) else k, f"{v:,}"] for k, v in counts.items()])
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Inspected {len(files)} CSV files; wrote {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
