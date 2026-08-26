# Portfolio and Résumé Copy

## Recommended GitHub Identity

**Repository name:** `Python_MSC_Catalog_Scraper`

**Project title:** Reliable MSC Catalog Extraction with Async Playwright

**GitHub description:**

Async Playwright catalog scraper with deterministic 121-page URL pagination,
incremental CSV persistence, and resume-by-MSC-number recovery. Jupyter compatible
and visible-browser by default.

## Portfolio Card Copy

**Category:** Python · Web automation

**Title:** Resumable Catalog Scraper

**Card description:** A browser-driven extraction pipeline that converts 121
catalog pages into structured product data while preserving completed records
through page, card, and notebook failures.

## Portfolio Description (35 words)

Built an asynchronous Playwright pipeline that extracts structured product data
across 121 catalog listing pages, persists every unique record immediately, and
resumes from existing MSC numbers after page errors, card failures, or interrupted
notebook runs.

## Résumé Bullets

- Developed an asynchronous Python and Playwright scraper that constructs the
  inclusive page range 1–121 and extracts eight product attributes plus page and
  timestamp provenance from rendered listing-card DOM elements.
- Engineered interruption-resilient CSV output by appending, flushing, and syncing
  each unique `MSC#`, then loading prior values to resume without rewriting saved
  records.
- Converted a working Jupyter notebook into an installable Python package with
  portable configuration, visible-browser and command-line execution, isolated
  card/page error handling, and 12 deterministic non-browser tests.

The 121-page figure is calculated directly from the configured inclusive range:
`121 - 1 + 1 = 121`. It describes attempted page URLs, not successful pages,
performance, accuracy, or production usage.

## Technical Skills Demonstrated

- Python 3 and `asyncio`
- Playwright browser automation
- Jupyter notebook event-loop integration
- DOM extraction with CSS and text selectors
- URL query parsing and deterministic pagination
- Text normalization and regular expressions
- Incremental CSV persistence with flush and file synchronization
- Resume and deduplication logic with Python sets
- Configuration validation and layered error isolation
- Standard-library unit tests and temporary-file testing
- Python package organization and technical documentation

## Storytelling Position

This project fits the existing portfolio narrative as an operational data system,
not merely a scraping script:

```text
Public catalog pages
        ↓
Rendered product-card extraction
        ↓
Normalized, durable CSV records
        ↓
Recoverable input for later pricing, catalog, or market analysis
```

The strongest story is the evolution from a static HTML prototype into a browser-
driven, Jupyter-compatible process designed around failure recovery. This aligns
with the rest of the portfolio: begin with an operational constraint, show the
data transformation, and explain how the result becomes decision-ready.

## Screenshot and Demo Plan

1. **Hero image:** create a 16:9 workflow graphic showing browser pages flowing
   through Playwright into an incremental CSV. Use the portfolio's dark green and
   warm neutral visual language.
2. **Visible-browser proof:** record a short, permitted run over one or two pages
   with the browser and terminal side by side. Avoid account information and
   unnecessary live product details.
3. **Resume demonstration:** use fictional CSV rows, stop the run, restart it, and
   show the existing `MSC#` count being loaded.
4. **Architecture screenshot:** capture the Mermaid workflow rendered in GitHub.
5. **Quality screenshot:** show the 12 passing non-browser tests.

Do not publish real scraped output or imply affiliation with MSC. Confirm that any
live access and screenshot content are appropriate before recording.
