#!/usr/bin/env bash
set -euo pipefail

# Team onboarding & Docker volume seeding helper (macOS / Linux)
# Usage:
#   ./scripts/setup-team.sh [--bundle-dir /path/to/Team_RAG_Offline_Bundle] [--hf-models /path/to/hf_models/hub]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

BUNDLE_DIR=""
HF_MODELS_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --bundle-dir)
      BUNDLE_DIR="${2:-}"
      shift 2
      ;;
    --hf-models)
      HF_MODELS_DIR="${2:-}"
      shift 2
      ;;
    -h|--help)
      echo "Usage: ./scripts/setup-team.sh [--bundle-dir <Team_RAG_Offline_Bundle>] [--hf-models <hf_models/hub>]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

# Auto-detect sibling ../Team_RAG_Offline_Bundle if not explicitly supplied
if [[ -z "$BUNDLE_DIR" && -d "$REPO_ROOT/../Team_RAG_Offline_Bundle" ]]; then
  BUNDLE_DIR="$(cd "$REPO_ROOT/../Team_RAG_Offline_Bundle" && pwd)"
fi

echo ">>> [1/5] Preparing .env files..."
if [[ -n "$BUNDLE_DIR" && -f "$BUNDLE_DIR/secrets/root.env" && ! -f ".env" ]]; then
  cp "$BUNDLE_DIR/secrets/root.env" ".env"
  echo "  Copied .env from offline bundle."
elif [[ ! -f ".env" ]]; then
  cp ".env.example" ".env"
  echo "  Created .env from .env.example."
else
  echo "  Preserved existing .env."
fi

AI_RAG_DIR="apps/ai_service/ai_rag"
if [[ -n "$BUNDLE_DIR" && -f "$BUNDLE_DIR/secrets/ai_rag.env" && ! -f "$AI_RAG_DIR/.env" ]]; then
  cp "$BUNDLE_DIR/secrets/ai_rag.env" "$AI_RAG_DIR/.env"
  echo "  Copied $AI_RAG_DIR/.env from offline bundle."
elif [[ ! -f "$AI_RAG_DIR/.env" ]]; then
  cp "$AI_RAG_DIR/.env.example" "$AI_RAG_DIR/.env"
  echo "  Created $AI_RAG_DIR/.env from .env.example."
else
  echo "  Preserved existing $AI_RAG_DIR/.env."
fi

echo ">>> [2/5] Preparing CLIProxyAPI local config & secrets..."
LOCAL_PROXY_DIR="$AI_RAG_DIR/config/cliproxyapi/local"
mkdir -p "$LOCAL_PROXY_DIR"
chmod 700 "$LOCAL_PROXY_DIR" || true

if [[ -n "$BUNDLE_DIR" && -f "$BUNDLE_DIR/secrets/cliproxyapi_local/config.yaml" && ! -f "$LOCAL_PROXY_DIR/config.yaml" ]]; then
  cp "$BUNDLE_DIR/secrets/cliproxyapi_local/config.yaml" "$LOCAL_PROXY_DIR/config.yaml"
  cp "$BUNDLE_DIR/secrets/cliproxyapi_local/credentials.env" "$LOCAL_PROXY_DIR/credentials.env"
  chmod 600 "$LOCAL_PROXY_DIR/config.yaml" "$LOCAL_PROXY_DIR/credentials.env" || true
  echo "  Copied CLIProxyAPI local/ from offline bundle."
else
  python3 "$AI_RAG_DIR/scripts/maintenance/init_cliproxyapi.py"
fi

echo ">>> [3/5] Checking RAG database dump..."
mkdir -p backups/rag
DUMP_FILE="backups/rag/hs_rag_18bb51f9.dump"
if [[ -n "$BUNDLE_DIR" && -f "$BUNDLE_DIR/backups/rag/hs_rag_18bb51f9.dump" && ! -f "$DUMP_FILE" ]]; then
  cp "$BUNDLE_DIR/backups/rag/hs_rag_18bb51f9.dump" "$DUMP_FILE"
  echo "  Copied $DUMP_FILE from offline bundle."
elif [[ -f "$DUMP_FILE" ]]; then
  echo "  Found existing $DUMP_FILE."
else
  echo "  [WARN] $DUMP_FILE not found yet."
  echo "         Download hs_rag_18bb51f9.dump from GitHub Releases / Team Drive and place it at:"
  echo "         $REPO_ROOT/$DUMP_FILE"
fi

echo ">>> [4/5] Seeding Docker volumes if offline assets are provided..."
# Let Docker Compose create named volumes cleanly without starting services yet
docker compose up --no-start >/dev/null 2>&1 || true

COMPOSE_PROJECT="$(docker compose config --format json | python3 -c "import json,sys; print(json.load(sys.stdin)['name'])")"
HF_VOL="${COMPOSE_PROJECT}_hf-cache"
AUTH_VOL="${COMPOSE_PROJECT}_cliproxyapi-auth"

if [[ -z "$HF_MODELS_DIR" && -n "$BUNDLE_DIR" && -d "$BUNDLE_DIR/hf_models/hub" ]]; then
  HF_MODELS_DIR="$BUNDLE_DIR/hf_models/hub"
fi

if [[ -n "$HF_MODELS_DIR" && -d "$HF_MODELS_DIR" ]]; then
  echo "  Seeding HuggingFace model cache into Docker volume '$HF_VOL' (may take 1-2 minutes)..."
  docker volume create "$HF_VOL" >/dev/null
  docker run --rm -v "$HF_MODELS_DIR:/src:ro" -v "$HF_VOL:/dst" alpine \
    sh -c 'mkdir -p /dst/hub && for d in /src/*; do [ -e "$d" ] || continue; b=$(basename "$d"); if [ ! -e "/dst/hub/$b" ]; then echo "    -> copying $b"; cp -a "$d" "/dst/hub/$b"; fi; done'
  echo "  HuggingFace models seeded."
else
  echo "  No offline HuggingFace models folder provided; models (~7.5 GB) will download on first container start."
fi

if [[ -n "$BUNDLE_DIR" && -f "$BUNDLE_DIR/secrets/cliproxyapi_auth_volume.tar.gz" ]]; then
  echo "  Seeding CLIProxyAPI OAuth tokens into Docker volume '$AUTH_VOL'..."
  docker volume create "$AUTH_VOL" >/dev/null
  docker run --rm -v "$AUTH_VOL:/dst" -v "$BUNDLE_DIR/secrets:/src:ro" alpine \
    sh -c 'if [ -z "$(ls -A /dst 2>/dev/null)" ]; then tar -xzf /src/cliproxyapi_auth_volume.tar.gz -C /dst; fi'
  echo "  CLIProxyAPI OAuth volume seeded (if it was empty)."
fi

echo ">>> [5/5] Team environment setup complete!"
echo ""
echo "Next steps:"
echo "  1. Ensure Docker Desktop has at least 12-16 GB RAM allocated."
echo "  2. Build & start database + full stack:"
echo "       DOCKER_BUILDKIT=0 COMPOSE_DOCKER_CLI_BUILD=0 docker compose up -d --build"
echo "  3. Restore RAG vector & Apache AGE database:"
echo "       ./scripts/restore-rag-db.sh"
echo "  4. Verify endpoints:"
echo "       curl --noproxy '*' http://127.0.0.1:8001/health"
echo "       curl --noproxy '*' http://127.0.0.1:8002/health"
echo "       open http://localhost:2828  (Administrator / admin)"
echo "       open http://localhost:8317/management.html  (if you still need to connect Google/Gemini OAuth)"
