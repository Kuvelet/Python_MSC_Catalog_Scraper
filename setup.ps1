param([switch]$Notebook, [string]$Python = 'python')
# Deliberate invocation installs the local package, dependencies and Chromium.
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    & $Python -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else "Python 3.10 or newer is required")'
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.10 or newer is required.' }
    $projectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $projectPython -PathType Leaf)) {
        & $Python -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
    }
    $requirementsFile = if ($Notebook) { 'requirements-notebook.txt' } else { 'requirements.txt' }
    & $projectPython -m pip install -r $requirementsFile
    if ($LASTEXITCODE -ne 0) { throw 'Package installation failed.' }
    & $projectPython -m playwright install chromium
    if ($LASTEXITCODE -ne 0) { throw 'Chromium installation failed.' }
    Write-Host 'Environment prepared. No scraper or notebook cell has run.'
} finally {
    Pop-Location
}
