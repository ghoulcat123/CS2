$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
Set-Location $project
& "$project\.venv\Scripts\python.exe" -m uvicorn cs2_intelligence.api:create_app --factory --host 127.0.0.1 --port 8765 --no-access-log --no-proxy-headers --limit-concurrency 32 --timeout-keep-alive 5 --h11-max-incomplete-event-size 16384
exit $LASTEXITCODE
