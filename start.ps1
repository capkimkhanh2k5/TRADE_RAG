<#
.SYNOPSIS
    Lệnh khởi động 1 bước (100% thuần Docker) cho Windows PowerShell.
    Tự động nhận diện NVIDIA CUDA GPU hoặc chạy Docker All-Core CPU.
.EXAMPLE
    .\start.ps1
    .\start.ps1 -Mode gpu
    .\start.ps1 -Mode cpu
    .\start.ps1 -Status
    .\start.ps1 -Stop
#>
param(
    [ValidateSet("auto", "gpu", "cpu")]
    [string]$Mode = "auto",
    [switch]$Status,
    [switch]$Stop
)

$ErrorActionPreference = "Stop"
$BenchDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $BenchDir

if ($Stop) {
    & (Join-Path $BenchDir "stop.ps1")
    exit $LASTEXITCODE
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Không tìm thấy lệnh 'docker'. Vui lòng cài đặt Docker Desktop." -ForegroundColor Red
    exit 1
}

try {
    docker info *> $null
    if ($LASTEXITCODE -ne 0) { throw "Docker not ready" }
} catch {
    Write-Host "❌ Docker Desktop chưa chạy. Vui lòng mở Docker Desktop trước khi chạy .\start.ps1." -ForegroundColor Red
    exit 1
}

function Test-NvidiaGpu {
    $smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if (-not $smi) { return $false }
    try {
        nvidia-smi -L *> $null
        if ($LASTEXITCODE -ne 0) { return $false }
        $info = (docker info 2>$null) -join "`n"
        return ($info -match "(?i)nvidia|cdi")
    } catch {
        return $false
    }
}

function Get-RagHealth {
    try {
        $raw = docker compose exec -T ai-rag-service curl -sf --max-time 3 http://127.0.0.1:8001/health 2>$null
        if ($LASTEXITCODE -eq 0 -and $raw) { return ($raw | ConvertFrom-Json) }
    } catch {}
    return $null
}

function Get-RagFromBackend {
    try {
        $raw = docker compose exec -T backend curl -sf --max-time 3 http://ai-rag-service:8001/health 2>$null
        if ($LASTEXITCODE -eq 0 -and $raw) { return ($raw | ConvertFrom-Json) }
    } catch {}
    return $null
}

function Get-RouterHealth {
    try {
        $raw = docker compose exec -T ai-router-service curl -sf --max-time 3 http://127.0.0.1:8002/health 2>$null
        if ($LASTEXITCODE -eq 0 -and $raw) { return ($raw | ConvertFrom-Json) }
    } catch {}
    return $null
}

function Get-FrontendCode {
    try {
        $code = docker compose exec -T frontend curl -sf --max-time 3 -o /dev/null -w "%{http_code}" -H "Host: logistics.local" http://127.0.0.1:8080/login 2>$null
        if ($LASTEXITCODE -eq 0 -and $code) { return $code.Trim() }
    } catch {}
    return "000"
}

function Show-Summary($ModeLabel, $Rag, $Router, $FrontendCode, $BackendLink) {
    $hw = $Rag.hardware
    $rhw = if ($Router -and $Router.hardware) { $Router.hardware } else { $Router }
    $device = "$($hw.device)".ToUpper()
    if ($hw.cuda_name) { $device = "$device ($($hw.cuda_name))" }
    $threads = "$($hw.torch_threads)/$($hw.cpu_count)"
    $rDevice = if ($rhw) { "$($rhw.device)".ToUpper() } else { "unknown" }
    $rThreads = if ($rhw) { "$($rhw.torch_threads)/$($rhw.cpu_count)" } else { "?/?" }
    $redisState = if ($Rag.redis_connected) { "Đang bật (Cache < 1.5s)" } else { "Không khả dụng" }
    $warmModels = ($Rag.warm_models -join ", ")

    Write-Host ""
    Write-Host "══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "  LOGISTICS AI COPILOT & DEEPRAG — HỆ THỐNG ĐÃ SẴN SÀNG" -ForegroundColor Green
    Write-Host "══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "  Chế độ Docker      : $ModeLabel"
    Write-Host "  ai-rag-service     : ready=$($Rag.ready) | Thiết bị: $device | Luồng CPU: $threads"
    Write-Host "  Warm time / Models : $($Rag.load_seconds)s | $warmModels"
    Write-Host "  Snapshot / Profile : $($Rag.snapshot) / $($Rag.profile)"
    Write-Host "  Redis Query Cache  : $redisState"
    Write-Host "  ai-router-service  : model_loaded=$($Router.model_loaded) | Thiết bị: $rDevice | Luồng: $rThreads"
    Write-Host "  Kết nối nội bộ     : backend -> ai-rag-service ($BackendLink)"
    Write-Host "  Giao diện Web      : http://localhost:2828 (HTTP $FrontendCode)"
    Write-Host "──────────────────────────────────────────────────────────────" -ForegroundColor DarkGray
    Write-Host "  Kiểm tra trạng thái: .\start.ps1 -Status"
    Write-Host "  Dừng hệ thống      : .\stop.ps1"
    Write-Host "══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host ""
}

if ($Status) {
    $rag = Get-RagHealth
    if (-not $rag) {
        Write-Host "⚠️  ai-rag-service chưa phản hồi. Hãy chạy .\start.ps1 để khởi động hệ thống." -ForegroundColor Yellow
        docker compose ps
        exit 1
    }
    $router = Get-RouterHealth
    $fe = Get-FrontendCode
    $be = Get-RagFromBackend
    $beLink = if ($be -and $be.ready) { "OK" } else { "KHÔNG KẾT NỐI ĐƯỢC" }
    $label = if ($rag.hardware.cuda_available) { "NVIDIA CUDA GPU (đang chạy)" } else { "Docker All-Core CPU (đang chạy)" }
    Show-Summary $label $rag $router $fe $beLink
    exit 0
}

$selected = $Mode
if ($selected -eq "auto") {
    $selected = if (Test-NvidiaGpu) { "gpu" } else { "cpu" }
}

if ($selected -eq "gpu") {
    if (-not (Test-NvidiaGpu)) {
        Write-Host "❌ Đã chọn -Mode gpu nhưng không phát hiện NVIDIA GPU + Docker NVIDIA runtime." -ForegroundColor Red
        exit 1
    }
    $modeLabel = "NVIDIA CUDA GPU (docker-compose.yml + docker-compose.gpu.yml)"
    Write-Host "🚀 [1/4] Phát hiện NVIDIA GPU — Khởi động stack ở chế độ CUDA GPU..." -ForegroundColor Cyan
    docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d
} else {
    $modeLabel = "Docker All-Core CPU (docker-compose.yml · 100% Docker)"
    Write-Host "🚀 [1/4] Khởi động 100% Docker (tự động tận dụng toàn bộ CPU cores)..." -ForegroundColor Cyan
    docker compose up -d
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "⏳ [2/4] Đang chờ ai-rag-service nạp BGE-M3 + Cascade (m3 & Qwen3)..."
$ragHealth = $null
for ($i = 0; $i -lt 90; $i++) {
    $ragHealth = Get-RagHealth
    if ($ragHealth -and $ragHealth.ready -eq $true) { break }
    Start-Sleep -Seconds 2
}
if (-not $ragHealth -or $ragHealth.ready -ne $true) {
    Write-Host "❌ ai-rag-service chưa sẵn sàng sau 180 giây. Xem log:" -ForegroundColor Red
    docker compose logs --tail 40 ai-rag-service
    exit 1
}

Write-Host "⏳ [3/4] Đang chờ ai-router-service & backend hoàn tất kết nối..."
$routerHealth = $null
for ($i = 0; $i -lt 30; $i++) {
    $routerHealth = Get-RouterHealth
    if ($routerHealth -and $routerHealth.model_loaded -eq $true) { break }
    Start-Sleep -Seconds 2
}

$backendHealth = $null
for ($i = 0; $i -lt 30; $i++) {
    $backendHealth = Get-RagFromBackend
    if ($backendHealth -and $backendHealth.ready -eq $true) { break }
    Start-Sleep -Seconds 2
}
if (-not $backendHealth) {
    Write-Host "❌ backend chưa kết nối được tới ai-rag-service." -ForegroundColor Red
    docker compose ps
    exit 1
}

$feCode = "000"
for ($i = 0; $i -lt 15; $i++) {
    $feCode = Get-FrontendCode
    if ($feCode -eq "200") { break }
    Start-Sleep -Seconds 2
}

Write-Host "✅ [4/4] Toàn bộ hệ thống đã khởi động xong." -ForegroundColor Green
Show-Summary $modeLabel $ragHealth $routerHealth $feCode "OK"
