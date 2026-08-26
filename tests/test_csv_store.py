import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from msc_direct_scraper.csv_store import (
    COLUMNS,
    ExistingCsvError,
    append_row,
    ensure_csv_has_header,
    load_existing_msc,
)


def make_row(msc_number: str) -> dict[str, str]:
    return {
        "Brand": "Example Industrial",
        "info1": "Example category",
        "info2": "Example product",
        "MSC#": msc_number,
        "MFR#": "EX-100",
        "StockStatus": "Example status",
        "Price": "$10.00",
        "DetailURL": f"https://example.invalid/product/details/{msc_number}",
        "PageURL": "https://example.invalid/catalog?page=1",
        "ScrapedAt": "2026-01-15 10:30:00",
    }


class CsvStoreTests(unittest.TestCase):
    def test_header_append_and_resume_round_trip(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "items.csv"
            ensure_csv_has_header(output)
            append_row(output, make_row("00000001"))
            append_row(output, make_row("00000002"))

            with output.open(newline="", encoding="utf-8-sig") as handle:
                rows = list(csv.DictReader(handle))

            self.assertEqual(tuple(rows[0]), COLUMNS)
            self.assertEqual(
                [row["MSC#"] for row in rows], ["00000001", "00000002"]
            )
            self.assertEqual(
                load_existing_msc(output), {"00000001", "00000002"}
            )

    def test_incremental_appends_write_only_one_utf8_bom(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "items.csv"
            ensure_csv_has_header(output)
            append_row(output, make_row("00000001"))
            append_row(output, make_row("00000002"))

            self.assertEqual(output.read_bytes().count(b"\xef\xbb\xbf"), 1)

    def test_existing_csv_without_msc_column_fails_before_resume(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "wrong-header.csv"
            output.write_text("Name,Price\nExample,$1.00\n", encoding="utf-8")

            with self.assertRaisesRegex(ExistingCsvError, "MSC#"):
                load_existing_msc(output)

    def test_header_creation_is_idempotent(self) -> None:
        with TemporaryDirectory() as directory:
            output = Path(directory) / "items.csv"
            ensure_csv_has_header(output)
            original = output.read_bytes()

            ensure_csv_has_header(output)

            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()

