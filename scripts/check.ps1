$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
Set-Location $project
& "$project\.venv\Scripts\ruff.exe" check .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$project\.venv\Scripts\ruff.exe" format --check .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$project\.venv\Scripts\python.exe" -m pytest
exit $LASTEXITCODE
