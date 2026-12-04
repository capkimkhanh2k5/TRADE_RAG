param(
    [string]$DumpName = "hs_rag_18bb51f9.dump"
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location $RepoRoot

$HostDumpPath = Join-Path "backups\rag" $DumpName
if (-not (Test-Path $HostDumpPath)) {
    throw "Dump file not found at $RepoRoot\$HostDumpPath. Download it from GitHub Releases / Team Drive first."
}

Write-Host ">>> [1/5] Ensuring postgres service is up & healthy..."
docker compose up -d postgres | Out-Null
for ($i = 0; $i -lt 30; $i++) {
    docker compose exec -T postgres pg_isready -U rag -d hs_rag 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep -Seconds 2
}

Write-Host ">>> [2/5] Installing extensions (vector, unaccent, age) and resetting rag schema..."
@'
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS age CASCADE;
DROP SCHEMA IF EXISTS rag CASCADE;
'@ | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag

Write-Host ">>> [3/5] Restoring rag schema from /rag-backups/$DumpName ..."
docker compose exec -T postgres pg_restore -U rag -d hs_rag --no-owner --no-privileges --exit-on-error "/rag-backups/$DumpName"

Write-Host ">>> [4/5] Rebuilding Apache AGE graph (customs_tariff_graph)..."
@'
LOAD 'age';
SET search_path = ag_catalog, "$user", public;
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM ag_catalog.ag_graph WHERE name = 'customs_tariff_graph') THEN
        PERFORM ag_catalog.drop_graph('customs_tariff_graph', true);
    END IF;
END $$;
'@ | docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag -f /rag-sql/002_apache_age_schema.sql | Out-Null
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag -f /rag-sql/003_customs_graph_age_data.sql | Out-Null

Write-Host ">>> [5/5] Verifying restored counts..."
@'
SELECT snapshot, count(*) AS chunks FROM rag.chunks GROUP BY snapshot;
SELECT count(*) AS embeddings FROM rag.embeddings;
SELECT * FROM rag.active;
'@ | docker compose exec -T postgres psql -U rag -d hs_rag

try {
    Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8001/reload" | Out-Null
    Write-Host "  Hot-reloaded running ai-rag-service."
} catch {
    Write-Host "  ai-rag-service is not listening yet (will load restored snapshot on start)."
}

Write-Host ">>> Restore completed successfully!"
