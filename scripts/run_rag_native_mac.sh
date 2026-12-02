#!/usr/bin/env bash
set -euo pipefail

# Chạy ai-rag-service native trên macOS Apple Silicon (tận dụng MPS GPU + toàn bộ CPU cores)
# Trước đó chạy các container còn lại bằng:
#   docker compose -f docker-compose.yml -f docker-compose.mac-native.yml up -d

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BENCH_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
RAG_DIR="$BENCH_DIR/apps/ai_service/ai_rag"

cd "$RAG_DIR"

if [ -f ".env" ]; then
  set -a
  # shellcheck disable=SC1091
  source ".env"
  set +a
fi

export PYTHONPATH="$RAG_DIR"
export RAG_DEVICE="${RAG_DEVICE:-mps}"
export TORCH_NUM_THREADS="${TORCH_NUM_THREADS:-auto}"
export RAG_PREWARM_CASCADE="${RAG_PREWARM_CASCADE:-true}"
export RAG_DB_HOST="${RAG_DB_HOST:-127.0.0.1}"
export RAG_DB_PORT="${RAG_DB_PORT:-55432}"
export RAG_GRAPH_ENGINE="${RAG_GRAPH_ENGINE:-apache_age}"
export CLIPROXYAPI_BASE_URL="${CLIPROXYAPI_BASE_URL:-http://127.0.0.1:8317/v1}"
export CLIPROXYAPI_REASONING_EFFORT="${CLIPROXYAPI_REASONING_EFFORT:-medium}"
export CLIPROXYAPI_AUX_MODEL="${CLIPROXYAPI_AUX_MODEL:-gemini-3.5-flash-lite}"
export CLIPROXYAPI_AUX_REASONING_EFFORT="${CLIPROXYAPI_AUX_REASONING_EFFORT:-low}"
export CLIPROXYAPI_FALLBACK_MODEL="${CLIPROXYAPI_FALLBACK_MODEL:-gemini-3.5-flash-lite}"
export CLIPROXYAPI_TIMEOUT_SECONDS="${CLIPROXYAPI_TIMEOUT_SECONDS:-60}"
export RAG_REDIS_CACHE_URL="${RAG_REDIS_CACHE_URL:-}"
export HF_HOME="${HF_HOME:-$HOME/.cache/huggingface}"

PYTHON_BIN="python3"
if [ -x "$RAG_DIR/.venv/bin/python" ]; then
  PYTHON_BIN="$RAG_DIR/.venv/bin/python"
fi

echo "[mac-native] Starting DeepRAG on $RAG_DEVICE (threads=$TORCH_NUM_THREADS, db=$RAG_DB_HOST:$RAG_DB_PORT)..."
exec "$PYTHON_BIN" -m uvicorn rag.api.http_server:app --host 0.0.0.0 --port 8001 --workers 1
