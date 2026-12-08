param(
    [switch]$Export,
    [switch]$SeedOnly,
    [switch]$WithRag,
    [string]$SiteName = "logistics.local",
    [string]$DbRootPassword = "admin"
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location $RepoRoot

$SnapshotDir = Join-Path $RepoRoot "backups\latest"

function Test-ErpData {
    Write-Host ">>> [VERIFY] Kiem tra nhanh do bao phu du lieu ERPNext & Logistics Wizard..." -ForegroundColor Cyan
    $pyCode = @"
import os, frappe
os.chdir('/home/frappe/frappe-bench/sites')
frappe.init(site='$SiteName')
frappe.connect()
tds = frappe.get_all('Trade Document', filters={'file_url': ['is', 'set']}, fields=['file_url'])
broken = sum(1 for d in tds if not os.path.exists(frappe.get_site_path('public', d.file_url.lstrip('/'))))
lanes = {}
for row in frappe.get_all('Customs Declaration', fields=['customs_lane']):
    lanes[row.customs_lane] = lanes.get(row.customs_lane, 0) + 1
print(f'  - Trade Cases       : {frappe.db.count("Trade Case")}')
print(f'  - Trade Documents   : {frappe.db.count("Trade Document")} (file_url={len(tds)}, broken_404={broken})')
print(f'  - Customs Lanes     : {lanes}')
print(f'  - System Users      : {frappe.db.count("User", {"user_type": "System User", "enabled": 1})}')
print(f'  - LCV Submitted     : {frappe.db.count("Landed Cost Voucher", {"docstatus": 1})}')
print(f'  - Sales Inv Submit  : {frappe.db.count("Sales Invoice", {"docstatus": 1})}')
print(f'  - Shipment Tracking : {frappe.db.count("Shipment Tracking")}')
print(f'  - Open/Esc Except.  : {frappe.db.count("Shipment Exception", {"status": ["in", ["Open", "Escalated"]]})}')
"@
    $pyCode | docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python -
}

$backendCid = (docker compose ps -q backend).Trim()
if (-not $backendCid) {
    Write-Host ">>> Khoi dong stack Docker..." -ForegroundColor Yellow
    docker compose up -d db redis-cache redis-queue backend frontend websocket queue-short queue-long | Out-Null
    Start-Sleep -Seconds 8
    $backendCid = (docker compose ps -q backend).Trim()
}

if ($Export) {
    Write-Host ">>> [EXPORT 1/3] Sao luu database & public files tu site '$SiteName'..." -ForegroundColor Cyan
    docker compose exec -T backend bench --site $SiteName backup --with-files
    New-Item -ItemType Directory -Force -Path $SnapshotDir | Out-Null

    $latestSql = (docker compose exec -T backend bash -c "ls -t sites/$SiteName/private/backups/*-database.sql.gz | head -n 1").Trim()
    $latestPub = (docker compose exec -T backend bash -c "ls -t sites/$SiteName/private/backups/*-files.tar | grep -v -- '-private-files\.tar$' | head -n 1").Trim()

    docker cp "${backendCid}:/home/frappe/frappe-bench/$latestSql" (Join-Path $SnapshotDir "database.sql.gz")
    if ($latestPub) {
        docker cp "${backendCid}:/home/frappe/frappe-bench/$latestPub" (Join-Path $SnapshotDir "files.tar")
    }
    $meta = @(
        "site=$SiteName"
        "updated_at=$((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'))"
        "source_sql=$(Split-Path -Leaf $latestSql)"
        "source_files=$(if ($latestPub) { Split-Path -Leaf $latestPub } else { 'none' })"
    )
    Set-Content -Path (Join-Path $SnapshotDir "backup_info.txt") -Value $meta
    Test-ErpData
    exit 0
}

$sqlFile = Join-Path $SnapshotDir "database.sql.gz"
$filesTar = Join-Path $SnapshotDir "files.tar"

if (-not $SeedOnly -and (Test-Path $sqlFile)) {
    Write-Host ">>> [1/5] Dang nap snapshot tu backups\latest\..." -ForegroundColor Cyan
    docker compose exec -T backend mkdir -p /tmp/demo_restore
    docker cp $sqlFile "${backendCid}:/tmp/demo_restore/database.sql.gz"
    $restoreCmd = "bench --site $SiteName restore /tmp/demo_restore/database.sql.gz --mariadb-root-password $DbRootPassword --force"
    if (Test-Path $filesTar) {
        docker cp $filesTar "${backendCid}:/tmp/demo_restore/files.tar"
        $restoreCmd += " --with-public-files /tmp/demo_restore/files.tar"
    }
    Write-Host ">>> [2/5] Dang ghi de MariaDB & public/files cho site '$SiteName'..." -ForegroundColor Cyan
    docker compose exec -T backend bash -c $restoreCmd
    docker compose exec -T backend rm -rf /tmp/demo_restore

    Write-Host ">>> [3/5] Chay bench migrate & cap nhat ngay demo dong (today/30d/all)..." -ForegroundColor Cyan
    docker compose exec -T backend bench --site $SiteName migrate
    Get-Content -Raw (Join-Path $RepoRoot "scripts\prepare_demo_data.py") | docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python -
    Write-Host ">>> [4/5] Xoa cache he thong..." -ForegroundColor Cyan
    docker compose exec -T backend bench --site $SiteName clear-cache
} else {
    Write-Host ">>> [SEED] Dang chay chuoi seed idempotent + prepare_demo_data.py..." -ForegroundColor Cyan
    $seedCosting = Join-Path $RepoRoot "scripts\seed_trade_cases_and_costing.py"
    if (Test-Path $seedCosting) {
        Get-Content -Raw $seedCosting | docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python -
    }
    docker compose exec -T backend bench --site $SiteName execute logistics_wizard.seed_demo_scenarios.seed_all_demo_scenarios
    Get-Content -Raw (Join-Path $RepoRoot "scripts\prepare_demo_data.py") | docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python -
    docker compose exec -T backend bench --site $SiteName migrate
    docker compose exec -T backend bench --site $SiteName clear-cache
}

Write-Host ">>> [5/5] Xac minh du lieu sau dong bo:" -ForegroundColor Cyan
Test-ErpData

if ($WithRag) {
    Write-Host ""
    Write-Host ">>> [RAG] Dang reset DeepRAG ve trang thai sach (chua co Chuong 91)..." -ForegroundColor Cyan
    & (Join-Path $ScriptDir "reset-demo-rag.ps1")
}

Write-Host "`nDONG BO DU LIEU DEMO THANH CONG! Truy cap http://localhost:2828" -ForegroundColor Green
