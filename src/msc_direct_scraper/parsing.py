"""Product-card extraction and small text-normalization helpers."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urljoin


BASE_URL = "https://www.mscdirect.com"
PRICE_RE = re.compile(r"\$\s*\d+(?:\.\d+)?")


def tidy(text: str | None) -> str | None:
    """Collapse whitespace and convert blank values to ``None``."""
    if not text:
        return None
    cleaned = " ".join(text.split()).strip()
    return cleaned or None


def extract_price(raw_text: str | None) -> str | None:
    """Extract the first simple dollar amount, retaining other text as fallback."""
    cleaned = tidy(raw_text)
    if cleaned is None:
        return None
    match = PRICE_RE.search(cleaned)
    return match.group(0).replace(" ", "") if match else cleaned


def build_detail_url(msc_number: str | None) -> str | None:
    """Build the detail-page URL used by the original scraper."""
    cleaned_msc = tidy(msc_number)
    if cleaned_msc is None:
        return None
    return urljoin(BASE_URL, f"/product/details/{cleaned_msc}")


async def safe_text(locator: Any, timeout_ms: int = 2_000) -> str | None:
    """Read a locator's first text value without failing the containing card."""
    try:
        if await locator.count() == 0:
            return None
        value = await locator.first.text_content(timeout=timeout_ms)
        return tidy(value)
    except Exception:
        return None


async def parse_card(card: Any) -> dict[str, str | None]:
    """Extract the supported fields from one MSC Direct product-card locator."""
    brand = await safe_text(card.locator("p.font-bold.uppercase.text-xs a"))
    info1 = await safe_text(card.locator("p.font-bold.text-sm a"))
    info2 = await safe_text(
        card.locator(r"p.hover\:underline.text-sm.line-clamp a")
    )
    msc_number = await safe_text(card.locator("span:has-text('MSC#') a"))
    manufacturer_number = await safe_text(
        card.locator("span:has-text('Mfr#') span.text-black")
    )
    stock_status = await safe_text(card.locator("p.text-success-available"))
    price_text = await safe_text(
        card.locator("p.text-xl.font-bold.whitespace-nowrap")
    )

    return {
        "Brand": brand,
        "info1": info1,
        "info2": info2,
        "MSC#": msc_number,
        "MFR#": manufacturer_number,
        "StockStatus": stock_status,
        "Price": extract_price(price_text),
        "DetailURL": build_detail_url(msc_number),
    }

