param(
    [string]$DumpName = "hs_rag_18bb51f9.dump"
)

$ErrorActionPreference = "Stop"
$runner = Join-Path $PSScriptRoot "sync_demo_data.py"
if (Get-Command python -ErrorAction SilentlyContinue) {
    & python $runner --rag-only --rag-dump $DumpName
} else {
    & py -3 $runner --rag-only --rag-dump $DumpName
}
exit $LASTEXITCODE
