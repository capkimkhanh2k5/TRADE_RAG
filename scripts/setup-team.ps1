param(
    [string]$BundleDir = "",
    [string]$HfModelsDir = ""
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location $RepoRoot

if (-not $BundleDir) {
    $AutoBundle = Join-Path $RepoRoot "..\Team_RAG_Offline_Bundle"
    if (Test-Path $AutoBundle) {
        $BundleDir = (Resolve-Path $AutoBundle).Path
    }
}

Write-Host ">>> [1/5] Preparing .env files..."
if ($BundleDir -and (Test-Path (Join-Path $BundleDir "secrets\root.env")) -and -not (Test-Path ".env")) {
    Copy-Item (Join-Path $BundleDir "secrets\root.env") ".env"
    Write-Host "  Copied .env from offline bundle."
} elseif (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "  Created .env from .env.example."
} else {
    Write-Host "  Preserved existing .env."
}

$AiRagDir = "apps\ai_service\ai_rag"
$AiRagEnv = Join-Path $AiRagDir ".env"
if ($BundleDir -and (Test-Path (Join-Path $BundleDir "secrets\ai_rag.env")) -and -not (Test-Path $AiRagEnv)) {
    Copy-Item (Join-Path $BundleDir "secrets\ai_rag.env") $AiRagEnv
    Write-Host "  Copied $AiRagEnv from offline bundle."
} elseif (-not (Test-Path $AiRagEnv)) {
    Copy-Item (Join-Path $AiRagDir ".env.example") $AiRagEnv
    Write-Host "  Created $AiRagEnv from .env.example."
} else {
    Write-Host "  Preserved existing $AiRagEnv."
}

Write-Host ">>> [2/5] Preparing CLIProxyAPI local config & secrets..."
$LocalProxyDir = Join-Path $AiRagDir "config\cliproxyapi\local"
if (-not (Test-Path $LocalProxyDir)) { New-Item -ItemType Directory -Path $LocalProxyDir | Out-Null }

if ($BundleDir -and (Test-Path (Join-Path $BundleDir "secrets\cliproxyapi_local\config.yaml")) -and -not (Test-Path (Join-Path $LocalProxyDir "config.yaml"))) {
    Copy-Item (Join-Path $BundleDir "secrets\cliproxyapi_local\config.yaml") (Join-Path $LocalProxyDir "config.yaml")
    Copy-Item (Join-Path $BundleDir "secrets\cliproxyapi_local\credentials.env") (Join-Path $LocalProxyDir "credentials.env")
    Write-Host "  Copied CLIProxyAPI local/ from offline bundle."
} else {
    python "$AiRagDir\scripts\maintenance\init_cliproxyapi.py"
}

Write-Host ">>> [3/5] Checking RAG database dump..."
$BackupDir = "backups\rag"
if (-not (Test-Path $BackupDir)) { New-Item -ItemType Directory -Path $BackupDir | Out-Null }
$DumpFile = Join-Path $BackupDir "hs_rag_18bb51f9.dump"

if ($BundleDir -and (Test-Path (Join-Path $BundleDir "backups\rag\hs_rag_18bb51f9.dump")) -and -not (Test-Path $DumpFile)) {
    Copy-Item (Join-Path $BundleDir "backups\rag\hs_rag_18bb51f9.dump") $DumpFile
    Write-Host "  Copied $DumpFile from offline bundle."
} elseif (Test-Path $DumpFile) {
    Write-Host "  Found existing $DumpFile."
} else {
    Write-Warning "$DumpFile not found yet. Download hs_rag_18bb51f9.dump from GitHub Releases / Team Drive and place it at $RepoRoot\$DumpFile"
}

Write-Host ">>> [4/5] Seeding Docker volumes if offline assets are provided..."
docker compose up --no-start 2>$null | Out-Null

$ComposeJson = docker compose config --format json | ConvertFrom-Json
$ComposeProject = $ComposeJson.name
$HfVol = "${ComposeProject}_hf-cache"
$AuthVol = "${ComposeProject}_cliproxyapi-auth"

if (-not $HfModelsDir -and $BundleDir -and (Test-Path (Join-Path $BundleDir "hf_models\hub"))) {
    $HfModelsDir = Join-Path $BundleDir "hf_models\hub"
}

if ($HfModelsDir -and (Test-Path $HfModelsDir)) {
    Write-Host "  Seeding HuggingFace cache into Docker volume '$HfVol'..."
    docker volume create $HfVol | Out-Null
    docker run --rm -v "${HfModelsDir}:/src:ro" -v "${HfVol}:/dst" alpine `
      sh -c 'mkdir -p /dst/hub && for d in /src/*; do [ -e "$d" ] || continue; b=$(basename "$d"); if [ ! -e "/dst/hub/$b" ]; then cp -a "$d" "/dst/hub/$b"; fi; done'
} else {
    Write-Host "  No offline HuggingFace models folder provided; models (~7.5 GB) will download on first start."
}

$AuthTar = if ($BundleDir) { Join-Path $BundleDir "secrets\cliproxyapi_auth_volume.tar.gz" } else { "" }
if ($AuthTar -and (Test-Path $AuthTar)) {
    $SecretsDir = Join-Path $BundleDir "secrets"
    Write-Host "  Seeding CLIProxyAPI OAuth tokens into Docker volume '$AuthVol'..."
    docker volume create $AuthVol | Out-Null
    docker run --rm -v "${AuthVol}:/dst" -v "${SecretsDir}:/src:ro" alpine `
      sh -c 'if [ -z "$(ls -A /dst 2>/dev/null)" ]; then tar -xzf /src/cliproxyapi_auth_volume.tar.gz -C /dst; fi'
}

Write-Host ">>> [5/5] Team environment setup complete!"
Write-Host "Next:"
Write-Host "  1. docker compose up -d --build"
Write-Host "  2. .\scripts\restore-rag-db.ps1"
