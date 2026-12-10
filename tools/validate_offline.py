"""Run the existing dependency-free suite and packaging checks without a browser."""
import ast
import csv
import dataclasses
import hashlib
import io
import json
from pathlib import Path
import platform
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "src"))


def main():
    checks = []

    def check(name, passed):
        checks.append({"name": name, "passed": bool(passed)})
        if not passed:
            raise AssertionError(name)

    for path in sorted((ROOT / "src").rglob("*.py")):
        compile(path.read_text(encoding="utf-8"), str(path.relative_to(ROOT)), "exec")
    check("All six canonical source modules compile", len(list((ROOT / "src").rglob("*.py"))) == 6)

    import msc_direct_scraper
    from msc_direct_scraper.__main__ import build_parser
    from msc_direct_scraper.csv_store import COLUMNS
    from msc_direct_scraper.parsing import extract_price

    check("Public package imports without loading Playwright", not any(name == "playwright" or name.startswith("playwright.") for name in sys.modules))
    check("Public package exports configuration and async entrypoint", callable(msc_direct_scraper.scrape_pages_incremental))
    parser = build_parser()
    flags = parser.parse_args(["--start-page", "2", "--end-page", "3", "--output", "data/offline-example.csv"])
    check("CLI parser accepts documented options without launching", flags.start_page == 2 and flags.end_page == 3)
    check("Known thousands-price limitation remains explicit", extract_price("$1,234.50") == "$1")

    config = json.loads((ROOT / "config.example.json").read_text(encoding="utf-8"))
    config.pop("notice")
    defaults = dataclasses.asdict(msc_direct_scraper.ScraperConfig())
    defaults["output_path"] = defaults["output_path"].as_posix()
    check("Reference configuration matches package defaults", config == defaults)

    notebook = json.loads((ROOT / "MSCScraper.ipynb").read_text(encoding="utf-8"))
    cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    check("Notebook has unexecuted configuration and run cells", len(cells) == 2 and all(cell.get("execution_count") is None and cell.get("outputs") == [] for cell in cells))
    for cell in cells:
        compile("".join(cell["source"]), cell["id"], "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    check("Notebook cells compile with top-level await", True)
    check("Notebook imports canonical package and awaits its API", "from msc_direct_scraper import" in "".join(cells[0]["source"]) and "".join(cells[1]["source"]).strip() == "await scrape_pages_incremental(config)")
    with (ROOT / "examples/sample_output.csv").open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        check("Fictional sample matches output schema", tuple(reader.fieldnames) == COLUMNS and len(rows) == 2)
        check("Fictional sample uses reserved example domains", all(".invalid/" in row["DetailURL"] and ".invalid/" in row["PageURL"] for row in rows))

    baseline = json.loads((ROOT / "docs/source-provenance.json").read_text(encoding="utf-8"))
    preserved = []
    for item in baseline["files"]:
        if item["requiredUnchanged"]:
            data = (ROOT / item["path"]).read_bytes()
            blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
            check("Baseline bytes preserved: " + item["path"], blob == item["blobSha"])
            preserved.append({"path": item["path"], "sha256": hashlib.sha256(data).hexdigest(), "blobSha": blob})

    stream = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    print(stream.getvalue())
    check("Existing suite contains exactly 12 tests", result.testsRun == 12)
    report = {
        "preparedDate": "2026-12-10", "python": platform.python_version(), "platform": sys.platform,
        "baselineCommit": baseline["baselineCommit"], "staticChecks": checks,
        "unitTests": {"run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped)},
        "preservedBaselineFiles": preserved,
        "passed": all(item["passed"] for item in checks) and result.wasSuccessful(),
        "browserLaunched": False, "dependencyInstallationPerformed": False, "networkRequests": 0,
        "scope": "Standard-library tests, source/package/notebook structure, and synthetic CSV data; no current-site or installed browser environment validation."
    }
    (ROOT / "docs/validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "tests": result.testsRun, "staticChecks": len(checks), "baselineFilesPreserved": len(preserved)}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
