param([Parameter(ValueFromRemainingArguments=$true)][string[]]$ScraperArguments)
# Deliberate invocation starts the package CLI; --help only displays its options.
$ErrorActionPreference = 'Stop'
$projectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython -PathType Leaf)) {
    throw 'Project environment is missing. Read docs/RECREATE.md.'
}
Push-Location -LiteralPath $PSScriptRoot
try {
    & $projectPython -m msc_direct_scraper @ScraperArguments
    if ($LASTEXITCODE -ne 0) { throw "Scraper exited with code $LASTEXITCODE" }
} finally {
    Pop-Location
}
