# MSC Product Listing Scraper

A Python package for collecting MSC Industrial Supply product listings into a structured CSV file. It brings product identifiers, descriptions, availability text, and displayed prices together for review, while saving each newly collected item as the run progresses.

## The business problem

Reviewing a large product category page by page makes it difficult to assemble a consistent list of products. Useful information is spread across individual listing cards, and a collection process that saves only at the end can lose earlier work when a later page fails.

This project addresses the collection step: turning repeated listing cards into a local table that can be filtered and inspected. It does not decide which products are equivalent or whether their prices are directly comparable.

## What I built

The package opens a visible Chromium browser and visits a configured range of category pages. For each new MSC product number, it collects the brand, two description fields, manufacturer part number, availability text, and displayed price. It also records the product link, requested listing-page URL, and collection time.

MSC# is the retailer's product identifier; MFR# is the manufacturer's part number. They are kept separately because they serve different identification purposes.

For example, a listing can become a row like this:

| Brand | MSC# | MFR# | Availability | Price |
|---|---|---|---|---|
| Example Industrial | 00000001 | EX-DAMP-100 | Example availability | $24.50 |

This is a fictional illustration of the output format, not a real MSC listing or current price. The complete ten-column example is in [examples/sample_output.csv](examples/sample_output.csv).

## How it works

1. Validate the run settings and read existing MSC identifiers from the output CSV.
2. Open Chromium and visit each configured page sequentially.
3. Read fields inside each product card and normalize whitespace.
4. Skip cards without an MSC identifier and identifiers already in the CSV.
5. Append each new row, flush the write, and request a filesystem sync before proceeding.

A rerun visits the configured pages again and skips saved identifiers. This reduces repeated rows, but it does not update prices for products already in the file.

## Technologies and system design

| Technology | Role |
|---|---|
| Python | Coordinates configuration, extraction, identifier tracking, and output. |
| Playwright and Chromium | Load rendered listing pages and read product-card fields. |
| Python asyncio | Supports the asynchronous browser API and notebook execution; pages remain sequential. |
| Dataclasses and URL parsing | Validate run settings and replace page parameters while preserving the rest of the URL. |
| CSV and filesystem operations | Write a consistent output schema and save accepted rows incrementally. |
| Python packaging and unittest | Separate configuration, parsing, storage, and orchestration, with independently testable non-browser components. |
| JupyterLab | Provides an optional notebook interface importing the same package. |

The main reliability decision is to save during collection. A failure on a later page does not require discarding rows already written successfully. The package isolates many page and card failures and attempts browser cleanup through finally blocks. These measures improve recovery, but do not guarantee complete coverage or protection against every storage failure.

## My contribution

I defined the target category and required product fields, supplied representative listing markup, and tested successive implementations. I directed the workflow toward a visible browser, explicit page-number navigation, and saving each row as it was collected. The implementation was developed with AI assistance.

## Why it matters

The output puts listing information into a form that can be reviewed in a spreadsheet or used as input to further analysis. Preserving both retailer and manufacturer identifiers helps with follow-up checks, while source URLs make individual records easier to revisit.

The project demonstrates a collection workflow and incremental persistence. No measured time savings, complete-category coverage, or downstream business impact is claimed.

## Current status and limitations

The repository contains the modular version 1.0.0 package, recreation documentation and a notebook interface. All 12 existing standard-library tests pass. The current validation is offline; a fresh live MSC run and dependency installation were not performed during this update.

- Start URL, page range, output path, browser visibility and action delay are configurable. Selectors and detail links remain MSC-specific. The default range 1–121 is not a current count of available pages.
- Failed pages are skipped without retry; existing identifiers are never refreshed.
- Prices remain text. A known regex defect reads a thousands-separated price such as $1,234.50 as $1. Availability extraction may miss non-available states, and partial records can be saved.
- Existing CSVs must contain an MSC# column, but the complete schema is not validated. There is no concurrent-writer lock, schema repair, or partial-line recovery.
- Offline tests cover configuration, URL construction, text helpers and CSV persistence. They do not establish current website compatibility or browser integration.

For implementation detail, see [docs/BEHAVIOR.md](docs/BEHAVIOR.md). Source lineage and packaging changes are recorded in [docs/PROVENANCE.md](docs/PROVENANCE.md). The existing [MIT license](LICENSE) is retained.
