param(
    [string]$DumpName = "hs_rag_18bb51f9.dump"
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location $RepoRoot

$HostDumpPath = Join-Path $RepoRoot "backups\rag\$DumpName"
if (-not (Test-Path $HostDumpPath)) {
    Write-Error "Khong tim thay file dump tai: $HostDumpPath"
    exit 1
}

Write-Host ">>> [1/4] Khoi phuc schema rag & do thi Apache AGE tu backups\rag\$DumpName..." -ForegroundColor Cyan
& (Join-Path $ScriptDir "restore-rag-db.ps1") -DumpName $DumpName

Write-Host ">>> [2/4] Xoa sach Redis Query Cache (redis-cache DB 1)..." -ForegroundColor Cyan
docker compose up -d redis-cache | Out-Null
docker compose exec -T redis-cache redis-cli -n 1 FLUSHDB

Write-Host ">>> [3/4] Hot-reload ai-rag-service (:8001)..." -ForegroundColor Cyan
$ragCid = (docker compose ps -q ai-rag-service).Trim()
if (-not $ragCid) {
    docker compose up -d ai-rag-service | Out-Null
}
$pyCheck = @"
import time, urllib.request, json
for _ in range(12):
    try:
        req = urllib.request.Request('http://127.0.0.1:8001/reload', data=b'{}', method='POST', headers={'Content-Type': 'application/json'})
        res = json.loads(urllib.request.urlopen(req, timeout=90).read().decode())
        print('  Reload response:', res)
        break
    except Exception as exc:
        print('  Waiting ai-rag-service...', exc)
        time.sleep(5)
health = json.loads(urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=15).read().decode())
print(f"  Health: status={health.get('status')} | ready={health.get('ready')} | snapshot={health.get('snapshot')} | redis={health.get('redis_connected')}")
if not health.get('ready'):
    raise SystemExit('ai-rag-service chua ready sau reload!')
"@
$pyCheck | docker compose exec -T ai-rag-service python -

Write-Host ">>> [4/4] Xac minh trang thai sach (CHUA co Chuong 91 Dong Ho trong KB & Staging)..." -ForegroundColor Cyan
$sqlVerify = @"
SELECT snapshot AS active_snapshot, profile FROM rag.active;
SELECT count(*) AS total_chunks FROM rag.chunks;
SELECT count(*) AS ch91_tariff_chunks FROM rag.chunks WHERE (chapter = '91' OR code LIKE '91%' OR source_text ILIKE '%9101%' OR source_text ILIKE '%9102%') AND COALESCE(dataset, '') <> 'scope';
SELECT count(*) AS staged_documents_cnt FROM rag.staged_documents;
SELECT count(*) AS staged_chunks_cnt FROM rag.staged_chunks;
SELECT count(*) AS approved_snapshots_cnt FROM rag.approved_snapshots;
"@
$sqlVerify | docker compose exec -T postgres psql -U rag -d hs_rag
$redisKeys = (docker compose exec -T redis-cache redis-cli -n 1 DBSIZE).Trim()
Write-Host "  Redis DB 1 keys remaining: $redisKeys"
Write-Host "`nDeepRAG da duoc reset ve trang thai sach (CHUA CO Chuong 91 Demo)!" -ForegroundColor Green
