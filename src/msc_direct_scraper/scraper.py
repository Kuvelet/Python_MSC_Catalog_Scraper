"""Async Playwright orchestration for deterministic catalog-page scraping."""

from __future__ import annotations

from datetime import datetime

from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright

from .config import ScraperConfig
from .csv_store import append_row, ensure_csv_has_header, load_existing_msc
from .parsing import parse_card


PRODUCT_CARD_SELECTOR = "div.tn-view-comp"
COOKIE_BUTTON_SELECTORS = (
    "button:has-text('Accept')",
    "button:has-text('I Agree')",
    "button:has-text('OK')",
)


async def close_cookie_banner_if_any(page: object) -> None:
    """Best-effort dismissal for the cookie-button labels seen in the notebook."""
    for selector in COOKIE_BUTTON_SELECTORS:
        try:
            button = page.locator(selector).first
            if await button.count() and await button.is_visible():
                await button.click()
                await page.wait_for_timeout(300)
                return
        except Exception:
            continue


async def scroll_product_page(page: object) -> None:
    """Scroll several times so dynamically rendered cards can settle."""
    try:
        for _ in range(5):
            await page.mouse.wheel(0, 600)
            await page.wait_for_timeout(250)
    except Exception:
        # Scrolling is helpful but not required for card extraction.
        return


async def scrape_pages_incremental(
    config: ScraperConfig | None = None,
) -> None:
    """Scrape configured pages, appending each new MSC number immediately."""
    config = config or ScraperConfig()
    config.validate()
    ensure_csv_has_header(config.output_path)
    seen_msc = load_existing_msc(config.output_path)
    print(
        f"Loaded {len(seen_msc)} already-scraped MSC# values "
        "from the existing CSV."
    )

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=config.headless,
            slow_mo=config.slow_mo_ms,
        )
        context = None

        try:
            context = await browser.new_context(
                viewport={
                    "width": config.viewport_width,
                    "height": config.viewport_height,
                },
                locale="en-US",
            )
            page = await context.new_page()

            for page_number in range(config.page_start, config.page_end + 1):
                page_url = config.page_url(page_number)
                print(f"\nPage {page_number}: {page_url}")

                try:
                    await page.goto(
                        page_url,
                        wait_until="domcontentloaded",
                        timeout=config.navigation_timeout_ms,
                    )
                    await close_cookie_banner_if_any(page)

                    try:
                        await page.wait_for_selector(
                            PRODUCT_CARD_SELECTOR,
                            timeout=config.selector_timeout_ms,
                        )
                    except PlaywrightTimeoutError:
                        print("  No product cards found before timeout. Skipping page.")
                        continue

                    await scroll_product_page(page)
                    cards = page.locator(PRODUCT_CARD_SELECTOR)
                    card_count = await cards.count()
                    print(f"  Cards found: {card_count}")

                    for index in range(card_count):
                        try:
                            item = await parse_card(cards.nth(index))
                            msc_number = item.get("MSC#")
                            if not msc_number or msc_number in seen_msc:
                                continue

                            row = {
                                **item,
                                "PageURL": page_url,
                                "ScrapedAt": datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S"
                                ),
                            }
                            append_row(config.output_path, row)
                            seen_msc.add(msc_number)
                        except Exception as error:
                            print(
                                f"  Card {index + 1}/{card_count} failed on "
                                f"page {page_number}. Error: {error}"
                            )
                            continue

                    print(f"  Saved so far: {len(seen_msc)} unique rows")
                except Exception as error:
                    print(f"  Page {page_number} failed. Error: {error}")
                    continue
        finally:
            try:
                if context is not None:
                    await context.close()
            finally:
                await browser.close()

    print(f"\nDone. CSV saved at:\n{config.output_path.resolve()}")
