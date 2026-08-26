# Reliable MSC Catalog Extraction with Async Playwright

An asynchronous Python pipeline that converts 121 MSC Direct catalog listing
pages into structured, resumable CSV data without losing completed work when a
card, page, or notebook run fails.

## Table of Contents

- [Project Overview](#project-overview)
- [Why Reliability Matters](#why-reliability-matters)
- [How the Project Evolved](#how-the-project-evolved)
- [Tools](#tools)
- [Data Source and Collected Fields](#data-source-and-collected-fields)
- [Architecture](#architecture)
- [Implementation](#implementation)
- [Error Handling and Resume Logic](#error-handling-and-resume-logic)
- [Installation](#installation)
- [Usage](#usage)
- [Safe Example Output](#safe-example-output)
- [Tests](#tests)
- [Results and Portfolio Value](#results-and-portfolio-value)
- [Responsible Use](#responsible-use)
- [Limitations](#limitations)
- [Next Steps](#next-steps)
- [Repository Structure](#repository-structure)
- [License](#license)
- [Author](#author)

## Project Overview

This project began with a practical catalog-data requirement: extract the brand,
product descriptions, MSC number, manufacturer number, availability, price, and
detail link for every product card in a specific MSC Direct category.

The first prototype treated the page as static HTML. After inspecting a complete
product card and working through the actual browser behavior, I moved the workflow
to Playwright. That change made it possible to run the scraper in a visible Chromium
window, wait for rendered product cards, and use selectors tied to the exact card
structure.

The larger challenge was not simply extracting one page. The category covered the
inclusive URL range `page=1` through `page=121`, and I wanted the process to remain
useful if a page timed out, one card changed, the browser stopped, or the notebook
was interrupted. I therefore designed the final version around incremental
persistence and record-level resume rather than one large in-memory export.

The result is a focused browser-automation project that demonstrates how I move
from raw HTML inspection to a decision-ready, recoverable dataset.

## Why Reliability Matters

Catalog data is useful only when the extraction process is repeatable and its
partial results can be trusted. A scraper that stores everything only after the
last page creates a single point of failure: an error near the end can discard all
prior work.

This implementation addresses that operational risk in three ways:

1. Every new product is appended to CSV immediately.
2. The file is flushed and synchronized before the next card is processed.
3. A later run reloads existing `MSC#` values and skips records already saved.

This design does not promise that every live page will always succeed. It ensures
that a local failure does not erase the valid records already collected and that a
rerun can continue using the CSV as its recovery state.

## How the Project Evolved

The final architecture came directly from the problems encountered while building
the working notebook:

| Stage | Challenge | Design decision |
|---|---|---|
| HTML inspection | The required values lived in several elements inside one repeating product card | Use the full `div.tn-view-comp` card as the extraction boundary and define field-specific selectors |
| Static prototype | A `requests` and Beautiful Soup version did not reproduce the desired visible-browser workflow | Move the implemented scraper to Playwright and rendered DOM locators |
| Browser visibility | I wanted to observe navigation and extraction while debugging | Launch Chromium in visible mode by default with a small Playwright action delay |
| Jupyter execution | Notebook environments already run an event loop | Expose an async scraper called with top-level `await`; keep `asyncio.run()` only in the command-line wrapper |
| Windows path error | A personal Windows path literal produced a Unicode escape error and was unsuitable for a public repository | Remove personal paths and use a configurable `pathlib.Path` output relative to the project |
| Pagination | Clicking a changing “Next” element was less deterministic than the known URL pattern | Replace the `page` query value and iterate over the inclusive range 1–121 |
| Long-run failure risk | A final bulk CSV write could lose the entire session | Append one row at a time, then call `flush()` and `os.fsync()` |
| Reruns | Restarting could duplicate completed records | Load existing `MSC#` values into a set and use them as the resume key |
| Partial markup failures | One missing element or changed card could stop the loop | Guard individual text reads and isolate exceptions at card and page levels |
| Public release | Browser-evasion behavior would be a poor portfolio default | Keep ordinary browser automation only; do not include bot-detection bypasses |

## Tools

- **Python 3.10+** for the package and command-line interface
- **Playwright for Python** for Chromium automation and DOM extraction
- **`asyncio`** for Jupyter-compatible browser execution
- **CSS and Playwright text selectors** for product-card parsing
- **Python CSV and filesystem APIs** for incremental persistence
- **`pathlib`** for portable output paths
- **Regular expressions** for the implemented simple price extraction
- **`urllib.parse`** for deterministic page-query construction
- **`unittest`** for dependency-free non-browser tests

The project exports CSV only. It does not implement JSON export, database loading,
detail-page scraping, proxy rotation, CAPTCHA handling, or access-control bypasses.

## Data Source and Collected Fields

The implemented source is the public listing-page URL used in the original
notebook:

```text
https://www.mscdirect.com/browse/tn?navid=2103997&page=1&viewType=list&action=ur
```

For each page, the scraper waits for `div.tn-view-comp` and extracts these values
from the listing card only:

| Column | Source or purpose |
|---|---|
| `Brand` | Brand link text |
| `info1` | Primary product-description link text |
| `info2` | Secondary product-description link text |
| `MSC#` | MSC product number and the resume/deduplication key |
| `MFR#` | Manufacturer part number shown in the card |
| `StockStatus` | Text matched by the implemented availability selector |
| `Price` | First simple dollar amount found in the displayed price text; cleaned text is retained as fallback |
| `DetailURL` | Product detail URL constructed from `MSC#` |
| `PageURL` | Listing page from which the row was collected |
| `ScrapedAt` | Local timestamp recorded when the row was appended |

The names `info1` and `info2` are intentionally preserved from the working
scraper. The conversation established their selectors and content, but not more
specific stable business labels.

## Architecture

```mermaid
flowchart LR
    A[Validate configuration] --> B[Create or inspect CSV]
    B --> C[Load existing MSC numbers]
    C --> D[Open Chromium]
    D --> E[Build URL for page 1 through 121]
    E --> F[Wait for rendered product cards]
    F --> G[Extract and normalize card fields]
    G --> H{MSC number present and new?}
    H -- No --> I[Skip card]
    H -- Yes --> J[Append CSV row]
    J --> K[Flush and fsync]
    I --> L{More cards or pages?}
    K --> L
    L -- Yes --> E
    L -- No --> M[Close browser]
```

## Implementation

### Step 1: Validate configuration and prepare the CSV

`ScraperConfig` validates the URL, page range, delays, timeouts, and viewport
dimensions. The storage layer creates the parent directory and writes the CSV
header before the browser starts.

If a non-empty output file already exists, it must contain an `MSC#` column.
Failing early protects the resume logic from silently writing duplicates into an
incompatible file.

### Step 2: Load the recovery key

The scraper reads every non-empty `MSC#` from the existing CSV into a Python set.
Set membership gives the card loop a simple rule:

```text
missing MSC#  -> skip because the row cannot be resumed safely
known MSC#    -> skip because it has already been saved
new MSC#      -> append and add it to the set
```

### Step 3: Construct deterministic page URLs

Instead of depending on a “Next” button, the URL utility replaces the `page`
query value while preserving the remaining parameters. The defaults attempt:

```text
page=1, page=2, ... page=121
```

The count of configured page URLs is calculated directly from the code:
`121 - 1 + 1 = 121`. It is not a claim that every page will always load or contain
products.

### Step 4: Extract one rendered product card

Playwright waits for the product-card selector, scrolls several times, and reads
each supported field independently. `safe_text()` converts missing or failed text
reads to `None`, while `tidy()` collapses repeated whitespace.

The price helper retains the behavior of the working scraper: it extracts the first
simple value matching a dollar sign, digits, and an optional decimal. When that
pattern is absent, it keeps the cleaned displayed text.

### Step 5: Persist each accepted record

The CSV is opened in append mode for every accepted row. After writing, the code
flushes Python's file buffer and requests an operating-system file sync. Only then
is the product number added to the in-memory `seen_msc` set.

The UTF-8 byte-order mark is written once with the header. Appends use plain UTF-8
so repeatedly opening the file does not add a new byte-order mark before every row.

## Error Handling and Resume Logic

- Cookie-banner dismissal is best effort for the English labels implemented in
  the working notebook.
- Missing field locators return `None` instead of failing the whole card.
- A missing `MSC#` prevents the card from being written because it cannot be
  deduplicated reliably.
- A card exception is printed and the next card is attempted.
- A navigation, selector, or other page exception is printed and the next page is
  attempted.
- Browser context and browser cleanup run inside `finally` blocks.
- Existing output with an incompatible header stops before browser extraction.
- Previously written rows remain available to the next run.

Resume is **record-based**, not a page checkpoint. A rerun still attempts the
configured page range, but known `MSC#` values are not appended again.

The project does not implement retry or exponential backoff. A failed page is
logged and skipped during that run.

## Installation

### 1. Download or clone the repository

```bash
git clone https://github.com/Kuvelet/Python_MSC_Catalog_Scraper.git
cd Python_MSC_Catalog_Scraper
```

Until the repository is published, the downloadable project folder can be used in
the same way.

### 2. Create a virtual environment

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install the package and Chromium

```bash
python -m pip install --upgrade pip
python -m pip install -e .
python -m playwright install chromium
```

No credentials, stored cookies, environment variables, or `.env` file are
required by the implemented scraper.

## Usage

### Command line: original behavior

Run pages 1 through 121 with a visible browser and the default incremental CSV:

```bash
python -m msc_direct_scraper
```

The installed console command is equivalent:

```bash
msc-direct-scraper
```

Default output:

```text
data/msc_scrape_incremental.csv
```

### Command line: explicit options

```bash
python -m msc_direct_scraper \
  --start-page 1 \
  --end-page 121 \
  --output data/msc_scrape_incremental.csv \
  --slow-mo-ms 50
```

Use `--headless` when a hidden browser is desired. The browser remains visible by
default. Use `--start-url` only for another listing page that uses the same product
card structure and a replaceable `page` query parameter.

```bash
python -m msc_direct_scraper --help
```

### Jupyter Notebook

The scraper remains notebook-native:

```python
from pathlib import Path

from msc_direct_scraper import ScraperConfig, scrape_pages_incremental

config = ScraperConfig(
    page_start=1,
    page_end=121,
    output_path=Path("data/msc_scrape_incremental.csv"),
    headless=False,
)

await scrape_pages_incremental(config)
```

Top-level `await` is intentional in Jupyter. The command-line wrapper uses
`asyncio.run()` because a normal Python process does not already have the
notebook's running event loop.

## Safe Example Output

[`examples/sample_output.csv`](examples/sample_output.csv) contains two fictional
records. The brand names, part numbers, statuses, timestamps, and host are examples;
the column structure matches the runtime output.

```csv
Brand,info1,info2,MSC#,MFR#,StockStatus,Price,DetailURL,PageURL,ScrapedAt
Example Industrial,Motion Control,Example Compact Damper,00000001,EX-DAMP-100,Example availability,$24.50,https://msc-example.invalid/product/details/00000001,https://msc-example.invalid/browse/tn?navid=EXAMPLE&page=1&viewType=list,2026-01-15 10:30:00
```

Real scraped output is intentionally excluded from the public repository.

## Tests

Run the non-browser test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

The 12 tests cover:

- Page-query construction and the default inclusive page range
- Configuration validation
- Text and simple price normalization
- Detail-URL construction
- CSV header creation and idempotence
- Incremental append behavior
- Single UTF-8 byte-order mark handling
- Loading `MSC#` values for resume
- Rejecting an incompatible existing CSV

The tests do not call the live website and do not claim that the current HTML still
matches the original selectors.

## Results and Portfolio Value

This project demonstrates an end-to-end extraction workflow rather than a single
HTML parsing example:

- Translating a supplied product-card HTML structure into stable DOM selectors
- Choosing browser automation after testing the initial static-page assumption
- Designing async execution for Jupyter rather than forcing a synchronous loop
- Replacing fragile UI pagination with deterministic URL construction
- Treating partial failure and interruption as normal operational conditions
- Separating configuration, extraction, normalization, storage, and command-line
  responsibilities into testable modules
- Converting a personal notebook script into an installable, documented repository

No performance rate, extraction accuracy percentage, production deployment, or
commercial usage is claimed. The only scale figure presented—121 page URLs—comes
directly from the configured inclusive range.

## Responsible Use

- Review the target site's current terms of use and `robots.txt` before running the
  scraper, and obtain any permission required for the intended use.
- Use conservative access patterns and do not burden the service.
- Do not bypass authentication, CAPTCHAs, rate limits, access controls, or blocks.
- Do not publish collected content merely because the extraction code is public.
- Remove real output, cookies, browser profiles, request headers, credentials, and
  local paths before committing changes.
- Treat prices and availability as point-in-time observations, not guaranteed data.

This is an independent portfolio project. It is not affiliated with, endorsed by,
or maintained by MSC Industrial Supply Co.

## Limitations

- The selectors depend on the listing-card markup observed during the original
  project and may require maintenance when the website changes.
- Only listing cards are parsed; product detail pages are not opened.
- The availability selector may return a blank value for differently styled stock
  states.
- The price expression does not support thousands separators.
- Page failures are skipped rather than retried.
- No configurable delay exists between complete page visits beyond the implemented
  scrolling and Playwright action delay.
- Parallel runs against the same output CSV are not supported.
- Partial source content can produce rows with blank optional fields.
- A live end-to-end run is not part of the deterministic test suite.

## Next Steps

These are possible improvements, not implemented capabilities:

- Add bounded retry and exponential backoff for page failures
- Add a configurable delay between page visits
- Save structured page-level checkpoint and error logs
- Add HTML fixtures or mocked Playwright locator tests for card extraction
- Detect selector drift and report a clear schema-change warning
- Review and scope detail-page extraction separately
- Implement and test additional export targets before documenting them

## Repository Structure

```text
Python_MSC_Catalog_Scraper/
├── data/
│   └── README.md
├── examples/
│   └── sample_output.csv
├── src/msc_direct_scraper/
│   ├── __init__.py
│   ├── __main__.py
│   ├── config.py
│   ├── csv_store.py
│   ├── parsing.py
│   └── scraper.py
├── tests/
│   ├── test_config.py
│   ├── test_csv_store.py
│   └── test_parsing.py
├── .gitignore
├── LICENSE
├── README.md
├── REVIEW.md
├── portfolio_resume.md
└── pyproject.toml
```

See [`REVIEW.md`](REVIEW.md) for the final public-release audit, verified behavior,
and remaining live-site uncertainties.

## License

The original source code is available under the [MIT License](LICENSE). This
license applies to the repository's code, not to MSC's website, trademarks, or
collected data.

## Author

**Can Kuvelet** — Data Analyst & Industrial Engineer

- [Portfolio](https://kuvelet.github.io/portfolio/)
- [GitHub](https://github.com/Kuvelet)
- [LinkedIn](https://www.linkedin.com/in/cankuvelet/)
