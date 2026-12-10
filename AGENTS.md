# MSC scraper continuation instructions

Read README.md, PROJECT_CONTEXT.json, docs/RECREATE.md, docs/BEHAVIOR.md, docs/PROVENANCE.md and docs/validation.json before recreating or changing this project.

## Canonical implementation

This is an update draft for the existing public repository `Kuvelet/Python_MSC_Catalog_Scraper`, based on commit `a4498501e2c5c339a853c113807eb7d883fb1ca0`. Do not create a duplicate MSC repository or replace this modular package with the older recovered single-file R08 scraper. R08 is a private recovery label, not the package version. The existing package version is 1.0.0, declared in pyproject.toml.

The canonical code is under src/msc_direct_scraper/. It includes validated configuration and query-based pagination, parsing helpers, CSV storage, asynchronous browser orchestration, and a CLI. `MSCScraper.ipynb` is an unexecuted notebook interface importing that package; the complete implementation is in the included source modules. Keep wrappers and documentation aligned with the module API rather than duplicating the scraper into a notebook cell.

The source modules, 12 existing tests, pyproject.toml, LICENSE, data/README.md and fictional sample_output.csv are preserved byte-for-byte from the remote baseline. Do not change their behavior as a side effect of packaging. Public documentation was revised and portable wrappers were added. Detailed lineage is in docs/PROVENANCE.md and docs/source-provenance.json.

## Recreation

Follow docs/RECREATE.md. A new computer needs Python 3.10+, a project-local .venv, installation of this package (editable installation is documented), and the Chromium build matched to the installed Playwright. Notebook use additionally needs JupyterLab and ipykernel. No original conversation, private company file, sibling scraper, cookie export, or personal path is required.

requirements.txt delegates runtime installation to pyproject.toml. The package declares playwright>=1.40,<2.0, not a historical exact lock. Record actual versions after a future authorized installation and smoke test. A passing offline suite does not prove browser integration or current website compatibility.

The input is ScraperConfig or CLI arguments, not an input CSV. config.example.json is a reference only; the package does not load JSON. Supplied launchers set the working directory to the repository root. Relative output paths resolve from the working directory.

Opening the notebook does not run cells. Its configuration cell is offline; its final await cell starts live scraping when deliberately executed. run.ps1 starts the CLI, setup.ps1 installs packages and Chromium, and open-jupyter.cmd opens Jupyter. Follow the current user's authorization for installation, live website access, and publication.

## Tests and important behavior

tools/validate_offline.py runs the existing 12 tests with src on sys.path, checks source and notebook syntax, and verifies package import does not load Playwright. It uses standard-library tools and temporary files. The public package deliberately defers the Playwright import until scraping is requested.

- Each configured page is visited once per loop; there is no inherited extra page-1 warm-up.
- Existing MSC# values are loaded and skipped. Every configured page is revisited; saved records are not refreshed.
- Each accepted row is appended, flushed and fsynced. The header uses UTF-8 with BOM; appends use plain UTF-8.
- Missing MSC# headers raise ExistingCsvError. Full schema validation, row repair and concurrent locking are absent.
- Failed pages/cards continue without retry. Browser/context cleanup uses nested finally blocks.
- The known thousands-separated price defect remains. Stock-state extraction is narrow.
- The old automation flag, static user agent and browser timezone override are absent. Do not reintroduce them from the recovered notebook.

Keep the README focused on the portfolio story; commands and operational detail belong in supporting documents. Preserve the existing MIT license. Do not invent impact numbers, exact historical dependencies, current-site reliability, or sole authorship. Exclude live CSVs, personal configuration, environment directories, browser state, logs and notebook outputs before committing. Examples are fictional.
