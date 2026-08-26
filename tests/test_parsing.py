import unittest

from msc_direct_scraper.parsing import build_detail_url, extract_price, tidy


class ParsingTests(unittest.TestCase):
    def test_tidy(self) -> None:
        cases = [
            (None, None),
            ("", None),
            (
                "  Hydraulic   Damper\nHeavy Duty  ",
                "Hydraulic Damper Heavy Duty",
            ),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(tidy(raw), expected)

    def test_extract_price_matches_original_behavior(self) -> None:
        cases = [
            (None, None),
            ("From $ 16.50 / ea.", "$16.50"),
            ("Call for price", "Call for price"),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(extract_price(raw), expected)

    def test_build_detail_url_uses_msc_number(self) -> None:
        self.assertEqual(
            build_detail_url(" 00483677 "),
            "https://www.mscdirect.com/product/details/00483677",
        )

    def test_build_detail_url_requires_a_value(self) -> None:
        self.assertIsNone(build_detail_url("  "))


if __name__ == "__main__":
    unittest.main()

