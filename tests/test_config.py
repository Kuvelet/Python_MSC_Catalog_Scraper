import unittest
from pathlib import Path

from msc_direct_scraper.config import (
    DEFAULT_START_URL,
    ScraperConfig,
    build_page_url,
)


class ConfigTests(unittest.TestCase):
    def test_build_page_url_replaces_page_and_preserves_parameters(self) -> None:
        result = build_page_url(DEFAULT_START_URL, 121)

        self.assertEqual(
            result,
            "https://www.mscdirect.com/browse/tn?"
            "navid=2103997&page=121&viewType=list&action=ur",
        )

    def test_build_page_url_adds_missing_page_parameter(self) -> None:
        result = build_page_url("https://example.test/items?view=list", 4)

        self.assertEqual(result, "https://example.test/items?view=list&page=4")

    def test_config_rejects_invalid_values(self) -> None:
        cases = [
            ({"page_start": 0}, "page_start"),
            ({"page_start": 5, "page_end": 4}, "page_end"),
            ({"slow_mo_ms": -1}, "slow_mo_ms"),
            ({"start_url": "not-a-url"}, "start_url"),
        ]
        for changes, message in cases:
            with self.subTest(changes=changes):
                values: dict[str, object] = {"output_path": Path("output.csv")}
                values.update(changes)
                with self.assertRaisesRegex(ValueError, message):
                    ScraperConfig(**values).validate()

    def test_default_page_range_is_inclusive_1_through_121(self) -> None:
        config = ScraperConfig()
        pages = range(config.page_start, config.page_end + 1)

        self.assertEqual(pages[0], 1)
        self.assertEqual(pages[-1], 121)
        self.assertEqual(len(pages), 121)


if __name__ == "__main__":
    unittest.main()

