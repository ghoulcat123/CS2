param([ValidateSet('start','stop','status')][string]$Action = 'status')
$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
$pgctl = "$project\.tools\postgresql\pgsql\bin\pg_ctl.exe"
if ($Action -eq 'start') {
    & $pgctl -D "$project\database\data" -l "$project\.secrets\postgres.log" -w start
} elseif ($Action -eq 'stop') {
    & $pgctl -D "$project\database\data" -w stop -m fast
} else {
    & $pgctl -D "$project\database\data" status
}
exit $LASTEXITCODE
