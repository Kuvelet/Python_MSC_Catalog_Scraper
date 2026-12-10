# MSC Product Listing Scraping

Python scraper for collecting MSC Industrial Supply category listings into CSV. The repository contains the modular version 1.0.0 package, a notebook interface, and supporting documentation.

## Input and output

Inputs are a category URL, page range, output path, and browser settings. The ten-column CSV contains brand, two description fields, MSC and manufacturer identifiers, availability text, price text, detail and category links, and collection time.

`MSC#` is the retailer's product identifier; `MFR#` is the manufacturer's part number. A record requires an MSC identifier. Price remains text; the scraper does not determine product equivalence or normalize prices for comparison.

## Implementation

Configuration, parsing, CSV storage, and browser orchestration are separate modules shared by the command-line and notebook interfaces. Pages are visited sequentially, with error handling for individual pages and cards.

| Technology | Use |
|---|---|
| Python / asyncio | Configuration, sequential collection, and asynchronous browser calls. |
| Playwright / Chromium | Rendered category pages and product-card extraction. |
| CSV / filesystem operations | Ten-column output, identifier tracking, and incremental writes. |
| JupyterLab | Notebook interface to the package. |

Each accepted row is appended, flushed, and submitted for filesystem synchronization before its identifier is marked as saved. Subsequent runs revisit the configured pages and skip saved MSC identifiers, including incomplete or older records. This does not refresh existing prices or resume from a stored page position.

## My work

I defined the target category and output fields, supplied listing markup, and tested successive implementations. I refined page navigation and per-record saving with AI coding assistance.

## Verification

Recorded validation passed 12 offline tests covering configuration, URL construction, parsing helpers, and CSV persistence, with additional source and notebook checks. These checks do not establish current website compatibility. Preserved price-parsing and availability issues are described in the behavior notes.

## References

- [Source modules](src/msc_direct_scraper/) and [notebook](MSCScraper.ipynb)
- [Output schema and implementation behavior](docs/BEHAVIOR.md)
- [Recorded validation](docs/validation.json) and [tests](tests/)
- [Source provenance and public-package changes](docs/PROVENANCE.md)
