"""Download the Indian e-commerce dataset and copy its CSV files unchanged."""

from pathlib import Path
import hashlib
import shutil

import kagglehub

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "indian" / "raw"


def digest(path: Path) -> bytes:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()


def main() -> None:
    path = kagglehub.dataset_download(
        "jatinkhandelwal112/indian-e-commerce-sales-analytics-dataset"
    )
    print("Path to dataset files:", path, flush=True)
    source_root = Path(path)
    files = sorted(p for p in source_root.rglob("*") if p.is_file() and p.suffix.lower() == ".csv")
    if not files:
        raise FileNotFoundError(f"No CSV files found in {source_root}")
    # Check all destinations before copying to avoid overwriting different data.
    for source in files:
        destination = RAW / source.relative_to(source_root)
        if destination.exists() and digest(source) != digest(destination):
            raise FileExistsError(f"Refusing to overwrite a different file: {destination}")
    for source in files:
        destination = RAW / source.relative_to(source_root)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            shutil.copy2(source, destination)
        if digest(source) != digest(destination):
            raise IOError(f"Copied file differs from source: {destination}")
        print(f"Verified {destination.relative_to(ROOT)} ({destination.stat().st_size:,} bytes)")
    print(f"Verified {len(files)} CSV file(s).")


if __name__ == "__main__":
    main()
