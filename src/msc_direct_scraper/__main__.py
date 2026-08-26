"""Command-line entry point."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
from typing import Sequence

from .config import DEFAULT_START_URL, ScraperConfig
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Scrape MSC Direct catalog pages into an incremental, resumable CSV."
        )
    )
    parser.add_argument(
        "--start-url",
        default=DEFAULT_START_URL,
        help="Catalog URL whose page query parameter will be replaced.",
    )
    parser.add_argument("--start-page", type=int, default=1)
    parser.add_argument("--end-page", type=int, default=121)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/msc_scrape_incremental.csv"),
        help="CSV output path (default: data/msc_scrape_incremental.csv).",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Hide the Chromium window. The browser is visible by default.",
    )
    parser.add_argument(
        "--slow-mo-ms",
        type=int,
        default=50,
        help="Delay Playwright actions by this many milliseconds (default: 50).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    config = ScraperConfig(
        start_url=args.start_url,
        page_start=args.start_page,
        page_end=args.end_page,
        output_path=args.output,
        headless=args.headless,
        slow_mo_ms=args.slow_mo_ms,
    )
    try:
        config.validate()
    except ValueError as error:
        build_parser().error(str(error))
    from .scraper import scrape_pages_incremental

    asyncio.run(scrape_pages_incremental(config))


if __name__ == "__main__":
    main()
