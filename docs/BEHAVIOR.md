# Current package behavior

The canonical implementation is the existing version 1.0.0 package under src/msc_direct_scraper/. It evolves the earlier incremental notebook design while preserving the ten-column output and identifier-based skipping semantics.

## Components and flow

- config.py contains frozen ScraperConfig and a query-aware page URL builder. CLI settings include start URL, range, output path, headless mode and action delay; the Python API also exposes timeouts and viewport.
- parsing.py isolates normalization, simple price extraction, detail URL construction and product-card selectors.
- csv_store.py creates the output, checks for an MSC# header, loads seen identifiers and appends rows with flush/fsync.
- scraper.py coordinates sequential Playwright navigation and card extraction with per-page/per-card error handling.
- __main__.py exposes the CLI. __init__.py defers importing Playwright until collection is requested, so configuration and storage tests do not need it installed.

There is no extra page-1 warm-up. Each requested page is visited once in the configured loop, even when the range starts above page 1. The browser context uses the configured viewport and en-US locale; no historical automation flag, static user-agent string or timezone override remains. Cleanup closes the context and browser through nested finally blocks.

## Data schema

| Column | Meaning |
|---|---|
| Brand | Brand-link text. |
| info1 | First description/title link selector. |
| info2 | Second description link selector. |
| MSC# | Retailer product identifier; required for acceptance and used for skipping. |
| MFR# | Manufacturer identifier text. |
| StockStatus | Text from the available-stock selector, if present. |
| Price | First simple dollar token, or cleaned text when no token matches. |
| DetailURL | Constructed MSC detail URL; no detail page is visited. |
| PageURL | Requested category URL; not verified against final page content. |
| ScrapedAt | Host-local naive timestamp in YYYY-MM-DD HH:MM:SS format. |

`info1` and `info2` retain source field names. They are selector-based text fields rather than a verified taxonomy. Price is a string with no currency code, unit, quantity-tier or numeric validation. The inherited regex still reads `$1,234.50` as `$1`; the package refactoring did not fix this defect. Availability extraction can miss non-available states, and blank fields can still be written for a valid identifier.

## Persistence and failures

The header is UTF-8 with BOM and is flushed/fsynced when created. Appends use plain UTF-8 and normalize keys to the ten-column schema, avoiding repeated BOM characters. Existing files without an MSC# column raise ExistingCsvError before browsing. This checks that required column's presence, not exact schema compatibility or row integrity.

Every accepted row is written before its identifier is added to the in-memory set. A rerun revisits all requested pages but skips every saved identifier, including stale or incomplete records. It is not a price-refresh workflow, last-page checkpoint, or transactional database. There is no concurrent-writer lock, duplicate removal, schema migration, partial-line repair, retry/backoff or failed-page manifest.

Page and card errors are printed and collection continues. A final Done message means the loop completed, not that all requested pages or fields succeeded. Context/browser cleanup is attempted even on failure, but durability still depends on the filesystem and interruptions can leave incomplete writes.

## Verification boundary

The inherited 12 tests exercise URL construction, selected configuration checks, text helpers, header/append/reload behavior, one-BOM output, and rejection of a missing MSC# header. The public preparation also checks source/notebook syntax, imports without Playwright, sample schema, and documented wrapper files. None of these checks visits the current website or validates browser selectors, real Playwright calls, completeness, current prices, operating-system browser dependencies, or measured business impact.
