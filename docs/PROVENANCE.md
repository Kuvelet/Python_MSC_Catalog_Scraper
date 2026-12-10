# Canonical source and public-draft adaptations

The canonical public baseline is [Kuvelet/Python_MSC_Catalog_Scraper](https://github.com/Kuvelet/Python_MSC_Catalog_Scraper) at commit `a4498501e2c5c339a853c113807eb7d883fb1ca0` (package version 1.0.0). All 17 tracked files were retrieved through the GitHub connector and verified against their Git blob hashes. The corresponding tree is `9e6211ae972efa9a7373c33fee30acbe9217bf40`.

The six source modules, three test files, pyproject.toml, LICENSE, data/README.md and examples/sample_output.csv remain byte-identical to that baseline. The existing MIT license is retained. The baseline README and other files are preserved separately in the owner's local review records; no private archive is required to recreate this package.

## Why this supersedes the recovered flat-file draft

The recovered R08 notebook was not the latest public implementation. During preparation, the existing modular repository was located. The earlier local publication draft based on R08 was set aside, and this package became the public baseline. No code from the older draft replaces the newer implementation.

Existing package changes compared with recovered R08 include:

- Configuration dataclass and validation; query-aware URL construction and CLI flags.
- Modular parsing, persistence and orchestration, plus lazy Playwright import.
- Removal of the old automation launch flag, static user agent and timezone override.
- Removal of the extra initial page-1 warm-up; navigation begins at the configured start page.
- Nested finally blocks for browser cleanup and broader per-page error isolation.
- Explicit failure when an existing CSV lacks MSC#; plain UTF-8 appends and fsync for header creation.
- Normalization of blank text and row keys, plus 12 non-browser tests.

Those changes already existed in the remote baseline. They were not newly implemented or live-validated in this preparation. Identifier-based skipping and the simple price-regex defect remain.

## New draft work

- Rewrote README.md as the agreed portfolio story, moving operational instructions into docs/RECREATE.md.
- Added AGENTS.md, PROJECT_CONTEXT.json, behavior notes and machine-readable source/validation records.
- Added an unexecuted notebook that imports the full included package and uses top-level await for collection.
- Added Windows setup, CLI and Jupyter launchers plus requirements files delegating package installation to pyproject.toml.
- Added reference-only configuration and fictional-example documentation; preserved the remote sample bytes.
- Added a standard-library validation wrapper around the existing tests and source/notebook checks.
- Refreshed REVIEW.md and portfolio_resume.md to reflect current scope and avoid presenting historical installation verification as newly repeated.
- Extended .gitignore for local secrets/configuration, logs and incidental runtime files.

No scraper module or existing test was changed. No dependency installation, browser launch, live collection, remote commit or publication occurred. Exact baseline/current file hashes and changes are recorded in source-provenance.json; checks are recorded in validation.json and preparation-checks.json.
