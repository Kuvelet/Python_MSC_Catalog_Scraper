# Recreate the existing MSC package on another computer

This repository is the complete installable `python-msc-catalog-scraper` package. The canonical implementation is under src/msc_direct_scraper/, with package metadata in pyproject.toml. No private recovery archive, company dataset or separate scraper repository is required. The existing remote is https://github.com/Kuvelet/Python_MSC_Catalog_Scraper.

## Environment and version scope

Python 3.10+ is required by the package. pyproject.toml declares `playwright>=1.40,<2.0` and the setuptools build backend. The matching Playwright Chromium browser is required for a live run. JupyterLab and ipykernel are optional notebook dependencies. A desktop/display is needed for the default visible browser.

There is no exact historical environment lock. requirements.txt installs the local package in editable mode, using the dependency declaration in pyproject.toml. requirements-notebook.txt adds notebook tools. The current preparation ran non-browser tests with the Python version recorded in docs/validation.json, without installing this package, Playwright or Chromium. It does not claim an installed browser environment was tested.

## Windows

Clone or download all repository files. From the repository root, after installation is authorized:

```powershell
python --version
.\setup.ps1 -Notebook
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe tools\validate_offline.py
```

Omit `-Notebook` for CLI-only use. The setup helper creates .venv, installs this package and its declared dependencies, and downloads the matching Chromium browser. It does not scrape. If a script execution policy prevents the helper, use these equivalent commands without changing persistent policy:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Use the environment interpreter for subsequent commands; an unrelated base Python may not have this package installed.

## macOS and Linux

From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-notebook.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pip check
.venv/bin/python tools/validate_offline.py
```

Linux may require additional Chromium system libraries. Inspect Playwright's diagnostics and obtain authorization for OS package changes. These platform instructions have not been installation-tested in this preparation.

## Configuration and inputs

The CLI exposes `--start-url`, `--start-page`, `--end-page`, `--output`, `--headless`, and `--slow-mo-ms`. `python -m msc_direct_scraper --help` displays them without importing Playwright or starting a browser. The installed console command `msc-direct-scraper` maps to the same entrypoint.

The notebook uses `ScraperConfig`, which also exposes navigation/selector timeouts and viewport dimensions. config.example.json lists all defaults but is not loaded. The package validates URL shape, page range, nonnegative action delay, positive timeouts and viewport dimensions.

The default URL is the original MSC category with navid=2103997. The default page range is 1–121 inclusive; it is not current last-page discovery. The URL builder replaces the page query parameter while preserving other parameters. Product selectors and constructed detail links remain MSC-specific, so changing the hostname does not turn this into a generic scraper.

Relative output paths resolve from the working directory. The supplied launchers use the repository root. There is no input CSV or credential configuration.

## Open the notebook

On Windows, open `open-jupyter.cmd`. The equivalent command, run with the environment Python from the repository root, is:

```sh
python -m jupyterlab --ServerApp.ip=127.0.0.1 --ServerApp.root_dir=. --ServerApp.default_url=/lab/tree/MSCScraper.ipynb
```

The notebook imports the included package. Its first code cell constructs and validates configuration without starting a browser. Its final cell uses top-level await and starts live collection only when deliberately executed. Opening the notebook alone does not run cells. Select the project environment's kernel.

The notebook's default configuration preserves the package defaults. Change page_end and output_path before a bounded test. Notebook event-loop and browser-subprocess integration have not been exercised here; use the CLI in a separate terminal and record any error before changing behavior if a notebook runtime cannot start Chromium.

## Deliberate collection

Only after live access is authorized, a one-page run with isolated output can be requested explicitly:

```powershell
.\.venv\Scripts\python.exe -m msc_direct_scraper --start-page 1 --end-page 1 --output data/one-page.csv
```

On macOS/Linux use `.venv/bin/python` in that command. `run.ps1` forwards arguments to the same CLI from the repository root. Invoking it without flags uses the inherited 121-page default. There is no separate manual store-selection pause in this project.

The scraper saves each new MSC identifier immediately. Reruns revisit all configured pages and skip previously saved identifiers. They do not refresh existing prices or resume from a saved page cursor. Preserve the user's existing output before changing configuration or starting a fresh snapshot; choose a different output file instead of deleting data.

## Offline checks and future environment records

The standard-library checker can run before dependency installation:

```sh
python tools/validate_offline.py
```

It adds src to the import path, runs the existing 12 unit tests, checks notebook/source compilation and validates the sample schema. It does not import the browser orchestration module or use the network. An alternative without installation is to set PYTHONPATH to src and run `python -m unittest discover -s tests -v`; the helper handles this import-path setup automatically.

After a real authorized installation, record the Python/OS versions, `python -m pip freeze`, `python -m playwright --version`, browser installation details, and what was actually tested. Keep machine-specific records local unless deliberately reviewed. Do not copy .venv or browser caches between computers. A package freeze or passing helper test does not certify current selectors, page coverage, or browser behavior.

## Runtime files

The default output is data/msc_scrape_incremental.csv. It has a UTF-8 BOM header and plain UTF-8 row appends. Preserve MSC# and MFR# as text in spreadsheets. There is no persistent login session or exported browser state. Do not run two writers against the same output; no locking or partial-row repair exists. Normal CSV output, environments, logs, local configuration and notebook checkpoints are excluded from Git.
