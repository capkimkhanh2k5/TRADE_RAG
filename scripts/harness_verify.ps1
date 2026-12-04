param(
    [switch]$Live,
    [string]$TestPattern = "test_*.py"
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "[STEP 1/3] Python Unit Tests (pattern: $TestPattern)" -ForegroundColor Cyan
$pyOut = & python -m unittest discover -s test -p $TestPattern -v 2>&1
$pyExit = $LASTEXITCODE
$pyOut | ForEach-Object { Write-Host $_ }
if ($pyExit -ne 0) {
    Write-Host "[FAIL] Python unit tests failed (exit=$pyExit)" -ForegroundColor Red
    exit $pyExit
}
Write-Host "[PASS] Python unit tests passed" -ForegroundColor Green

Write-Host "[STEP 2/3] JS Syntax Check (doctype & page scripts)" -ForegroundColor Cyan
$jsFiles = @(
    Get-ChildItem -Path "apps\logistics_wizard\logistics_wizard\doctype" -Filter "*.js" -Recurse -ErrorAction SilentlyContinue
    Get-ChildItem -Path "apps\logistics_wizard\logistics_wizard\page" -Filter "*.js" -Recurse -ErrorAction SilentlyContinue
)
foreach ($f in $jsFiles) {
    & node --check $f.FullName 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[FAIL] JS syntax error: $($f.FullName)" -ForegroundColor Red
        exit 1
    }
    Write-Host "  [OK] $($f.Name)"
}
Write-Host "[PASS] JS syntax check passed ($($jsFiles.Count) files)" -ForegroundColor Green

if ($Live) {
    Write-Host "[STEP 3/3] Live Docker & HTTP Health Check" -ForegroundColor Cyan
    $containers = & docker ps --filter "name=logistics_erpnext_rag" --format "{{.Names}}: {{.Status}}" 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[FAIL] Docker daemon unreachable" -ForegroundColor Red
        exit 1
    }
    $containers | ForEach-Object { Write-Host "  $_" }
    try {
        $resp = Invoke-WebRequest -Uri "http://localhost:2828/api/method/ping" -UseBasicParsing -TimeoutSec 10
        Write-Host "[PASS] HTTP $($resp.StatusCode): $($resp.Content)" -ForegroundColor Green
    } catch {
        Write-Host "[FAIL] HTTP ping failed: $($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "[SKIP] Live Docker Gate (pass -Live to enable)" -ForegroundColor Yellow
}

Write-Host "[DONE] Harness verification completed." -ForegroundColor Green
