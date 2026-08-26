"""Public package interface for the MSC Direct incremental scraper."""

from __future__ import annotations

from .config import ScraperConfig

__all__ = ["ScraperConfig", "scrape_pages_incremental"]


async def scrape_pages_incremental(config: ScraperConfig | None = None) -> None:
    """Load Playwright only when a browser run is requested."""
    from .scraper import scrape_pages_incremental as run_scraper

    await run_scraper(config)
