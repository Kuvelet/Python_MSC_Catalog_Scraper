"""Configuration and page-URL construction."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


DEFAULT_START_URL = (
    "https://www.mscdirect.com/browse/tn?"
    "navid=2103997&page=1&viewType=list&action=ur"
)


def build_page_url(start_url: str, page_number: int) -> str:
    """Return ``start_url`` with its ``page`` query value replaced."""
    if page_number < 1:
        raise ValueError("page_number must be at least 1")

    parsed = urlsplit(start_url)
    query_items = parse_qsl(parsed.query, keep_blank_values=True)
    updated_items: list[tuple[str, str]] = []
    page_was_present = False

    for key, value in query_items:
        if key == "page":
            if not page_was_present:
                updated_items.append((key, str(page_number)))
                page_was_present = True
            continue
        updated_items.append((key, value))

    if not page_was_present:
        updated_items.append(("page", str(page_number)))

    return urlunsplit(
        (
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            urlencode(updated_items),
            parsed.fragment,
        )
    )


@dataclass(frozen=True, slots=True)
class ScraperConfig:
    """Runtime settings with defaults matching the original notebook scraper."""

    start_url: str = DEFAULT_START_URL
    page_start: int = 1
    page_end: int = 121
    output_path: Path = Path("data/msc_scrape_incremental.csv")
    headless: bool = False
    slow_mo_ms: int = 50
    navigation_timeout_ms: int = 60_000
    selector_timeout_ms: int = 30_000
    viewport_width: int = 1_440
    viewport_height: int = 900

    def validate(self) -> None:
        """Raise ``ValueError`` when settings cannot produce a valid run."""
        parsed = urlsplit(self.start_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("start_url must be an absolute HTTP or HTTPS URL")
        if self.page_start < 1:
            raise ValueError("page_start must be at least 1")
        if self.page_end < self.page_start:
            raise ValueError("page_end must be greater than or equal to page_start")
        if self.slow_mo_ms < 0:
            raise ValueError("slow_mo_ms cannot be negative")
        if self.navigation_timeout_ms <= 0 or self.selector_timeout_ms <= 0:
            raise ValueError("timeouts must be positive")
        if self.viewport_width <= 0 or self.viewport_height <= 0:
            raise ValueError("viewport dimensions must be positive")

    def page_url(self, page_number: int) -> str:
        """Build the deterministic URL for one configured page."""
        return build_page_url(self.start_url, page_number)

