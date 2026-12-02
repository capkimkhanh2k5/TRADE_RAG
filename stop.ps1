# Dừng toàn bộ Docker stack (KHÔNG xóa volume để giữ nguyên dữ liệu MariaDB, PostgreSQL RAG, sites).
$ErrorActionPreference = "Stop"
$BenchDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $BenchDir

Write-Host "🛑 Đang dừng toàn bộ dịch vụ Logistics AI Copilot & DeepRAG..." -ForegroundColor Yellow
docker compose down
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "✅ Đã dừng sạch toàn bộ container (dữ liệu database và sites được giữ nguyên)." -ForegroundColor Green
