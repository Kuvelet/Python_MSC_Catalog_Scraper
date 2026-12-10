# MSC Product Listing Scraping

**Turn an industrial supplier's category pages into a product list that can be reviewed in a spreadsheet.**

## The business problem

Someone researching an MSC Industrial Supply category needs to bring together descriptions, product numbers, availability and prices before reviewing the listings as a group. Copying individual cards creates repetitive work. A collection process that saves only at the end also puts earlier work at risk if a later page fails.

This project automates that collection step and saves each accepted product as it is found.

## What I built

I developed a Python scraper that visits a chosen range of category pages and creates a CSV file—a table that spreadsheet tools can open. Rows contain brand, descriptions, product numbers, availability text, price text, source links and collection time.

The **MSC#** identifies the retailer's catalog product; the **MFR#** is the manufacturer's part number. Both are retained for follow-up research.

The fictional example shows a compact damper with MSC# 00000001, manufacturer number EX-DAMP-100 and price text $24.50. Its description and links provide context alongside the amount.

## How it works

1. **Choose the scope.** Validate a category URL, page range and destination CSV before opening the browser.
2. **Read previous progress.** Existing MSC identifiers are loaded from the output file.
3. **Collect listing cards.** Chromium visits pages sequentially. The scraper reads fields and accepts records with an MSC identifier not already saved.
4. **Save during collection.** Append each accepted row, flush the buffers and request a filesystem sync before marking its identifier as saved.

A rerun revisits the configured pages and skips identifiers already in the CSV, including incomplete or older records. This supports adding unseen products; it does not refresh saved prices or resume from a stored page position.

## Technologies and system design

| Technology | Role |
|---|---|
| Python | Coordinates settings, extraction, identifier tracking and output. |
| Playwright and Chromium | Load rendered category pages and read product cards in a browser. |
| Python asyncio | Drives the asynchronous browser API with sequential page visits. |
| CSV and filesystem operations | Preserve a consistent ten-column table and save rows incrementally. |
| JupyterLab | Provides a notebook interface to the same package. |
| unittest | Checks configuration, URL construction, parsing helpers and CSV storage offline. |

Configuration, parsing, storage and browser orchestration are separate modules, shared by the command-line and notebook interfaces. Page and card error handling lets collection continue after individual failures; cleanup closes browser resources. Saving throughout the run preserves successfully written work independently of later pages.

## My contribution

I defined the target category and required fields, supplied representative listing markup, and tested successive implementations. I directed the workflow toward a visible browser, explicit page navigation and saving each row as it was collected. Development used AI assistance; Playwright supplies the browser automation, and MSC supplies the underlying catalog information.

## Why it matters

The table supports filtering and reviewing listings together, with identifiers and links for checking records against the supplier. These are demonstrated output capabilities; business impact and time savings have not been measured.

## Current scope

The public repository contains the complete modular version 1.0.0 implementation, notebook interface, tests and fictional example output. It collects MSC category listings using site-specific extraction rules; it does not determine product equivalence.

The recorded validation passed 12 offline tests covering configuration, text helpers and CSV persistence, plus source and notebook checks. Those checks establish behavior of the tested components, rather than current website compatibility. Detailed price-parsing and availability boundaries are documented with the implementation below.

## Technical review

- [Source modules](src/msc_direct_scraper/) — configuration, extraction, storage and orchestration.
- [Behavior and output schema](docs/BEHAVIOR.md) — field definitions, identifier skipping and extraction boundaries.
- [Verification evidence](docs/validation.json) and [tests](tests/) — recorded checks and their scope.
- [Example output](examples/sample_output.csv) and [source history](docs/PROVENANCE.md) — fictional records and the package's development lineage.
