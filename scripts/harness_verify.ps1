param(
    [switch]$Live,
    [switch]$All,
    [string]$TestPattern = ""
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$ActiveTests = @(
    "test/test_admin_ops_enhancements.py",
    "test/test_m1_onboarding_and_digest.py",
    "test/test_m2_predictive_and_guardian.py",
    "test/test_m3_ocr_and_crosscheck.py",
    "test/test_m6_rules.py",
    "test/test_stage_gate_integration.py",
    "test/test_responsibility_assignment.py",
    "test/test_phase1_foundation_bugfixes.py",
    "test/test_phase2_1_warehouse_validation.py",
    "test/test_phase2_2_purchase_receipt_integration.py",
    "test/test_phase2_3_warehouse_ui_security.py",
    "test/test_phase2_4_m5_runtime_fixes.py"
)

if ($All -or $TestPattern) {
    $pat = if ($TestPattern) { $TestPattern } else { "test_*.py" }
    Write-Host "[STEP 1/3] Python Unit Tests (all/pattern: $pat)" -ForegroundColor Cyan
    $pyOut = & python -m unittest discover -s test -p $pat -v 2>&1
} else {
    Write-Host "[STEP 1/3] Python Unit Tests (Active M1-M6 & Ops Suite: $($ActiveTests.Count) files)" -ForegroundColor Cyan
    $pyOut = & python -m unittest @ActiveTests -v 2>&1
}
$pyExit = $LASTEXITCODE
$pyOut | ForEach-Object { Write-Host $_ }
if ($pyExit -ne 0) {
    Write-Host "[FAIL] Python unit tests failed (exit=$pyExit)" -ForegroundColor Red
    exit $pyExit
}
Write-Host "[PASS] Python unit tests passed" -ForegroundColor Green

Write-Host "[STEP 2/3] JS Syntax & Stage Gate UI Tests" -ForegroundColor Cyan
$jsFiles = @(
    Get-ChildItem -Path "apps\logistics_wizard\logistics_wizard\doctype" -Filter "*.js" -Recurse -ErrorAction SilentlyContinue
    Get-ChildItem -Path "apps\logistics_wizard\logistics_wizard\page" -Filter "*.js" -Recurse -ErrorAction SilentlyContinue
    Get-ChildItem -Path "apps\logistics_wizard\logistics_wizard\public\js" -Filter "*.js" -ErrorAction SilentlyContinue | Where-Object { $_.Name -notlike "*.min.js" -and $_.Name -ne "smart_workflow_widget.js" }
)
foreach ($f in $jsFiles) {
    & node --check $f.FullName 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[FAIL] JS syntax error: $($f.FullName)" -ForegroundColor Red
        exit 1
    }
    Write-Host "  [OK] $($f.Name)"
}
& node test/test_stage_gate_ui.js
if ($LASTEXITCODE -ne 0) {
    Write-Host "[FAIL] Stage Gate UI JS tests failed" -ForegroundColor Red
    exit 1
}
Write-Host "[PASS] JS syntax ($($jsFiles.Count) files) & Stage Gate UI tests passed" -ForegroundColor Green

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
