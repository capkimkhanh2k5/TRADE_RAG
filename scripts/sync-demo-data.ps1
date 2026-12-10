param(
    [switch]$Export,
    [switch]$SeedOnly,
    [switch]$WithRag,
    [string]$SiteName = "logistics.local",
    [string]$DbRootPassword = "admin"
)

$ErrorActionPreference = "Stop"
$flags = @("--site", $SiteName, "--db-root-password", $DbRootPassword)
if ($Export) { $flags += "--export" }
if ($SeedOnly) { $flags += "--seed-only" }
if ($WithRag) { $flags += "--with-rag" }
$runner = Join-Path $PSScriptRoot "sync_demo_data.py"
if (Get-Command python -ErrorAction SilentlyContinue) {
    & python $runner @flags
} else {
    & py -3 $runner @flags
}
exit $LASTEXITCODE
