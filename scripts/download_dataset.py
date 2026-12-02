"""Download the Olist Kaggle dataset and copy its CSV files into data/raw."""

from __future__ import annotations

import shutil
from pathlib import Path

import kagglehub


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def main() -> None:
    """Download the dataset through kagglehub and preserve CSV metadata on copy."""
    path = kagglehub.dataset_download("olistbr/brazilian-ecommerce")
    download_dir = Path(path)
    print("Path to dataset files:", download_dir)

    csv_files = sorted(
        file for file in download_dir.rglob("*") if file.is_file() and file.suffix.lower() == ".csv"
    )
    if not csv_files:
        raise FileNotFoundError(f"No CSV files were found in {download_dir}")

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    destination_names: set[str] = set()
    for source in csv_files:
        if source.name in destination_names:
            raise ValueError(f"Multiple downloaded CSV files share the name: {source.name}")
        destination_names.add(source.name)
        destination = RAW_DATA_DIR / source.name
        shutil.copy2(source, destination)
        print(f"Copied {source.name} -> {destination.relative_to(PROJECT_ROOT)}")

    print(f"Copied {len(csv_files)} CSV file(s) into {RAW_DATA_DIR.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
