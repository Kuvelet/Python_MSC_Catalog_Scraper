"""Durable, incremental CSV storage and resume-state loading."""

from __future__ import annotations

import csv
import os
from pathlib import Path
from typing import Mapping


COLUMNS = (
    "Brand",
    "info1",
    "info2",
    "MSC#",
    "MFR#",
    "StockStatus",
    "Price",
    "DetailURL",
    "PageURL",
    "ScrapedAt",
)


class ExistingCsvError(ValueError):
    """Raised when an existing output file is unsafe to resume."""


def ensure_csv_has_header(path: Path) -> None:
    """Create the output directory and a UTF-8 CSV header when needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.is_dir():
        raise IsADirectoryError(f"CSV output path is a directory: {path}")
    if path.exists() and path.stat().st_size > 0:
        return

    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        csv.DictWriter(handle, fieldnames=COLUMNS).writeheader()
        handle.flush()
        os.fsync(handle.fileno())


def load_existing_msc(path: Path) -> set[str]:
    """Load existing non-empty ``MSC#`` values for interruption-safe resume."""
    path = Path(path)
    if not path.exists() or path.stat().st_size == 0:
        return set()

    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "MSC#" not in reader.fieldnames:
            raise ExistingCsvError(
                f"Existing CSV must contain an 'MSC#' column before resume: {path}"
            )
        return {
            value
            for row in reader
            if (value := (row.get("MSC#") or "").strip())
        }


def append_row(path: Path, row: Mapping[str, object]) -> None:
    """Append one row, then flush Python and operating-system file buffers."""
    path = Path(path)
    normalized_row = {column: row.get(column) for column in COLUMNS}

    # The header is written with utf-8-sig; plain utf-8 avoids a BOM per append.
    with path.open("a", newline="", encoding="utf-8") as handle:
        csv.DictWriter(handle, fieldnames=COLUMNS).writerow(normalized_row)
        handle.flush()
        os.fsync(handle.fileno())

