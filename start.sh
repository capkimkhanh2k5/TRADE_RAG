#!/usr/bin/env bash
set -euo pipefail

# Lệnh khởi động 1 bước (100% thuần Docker) — Tự động chọn cấu hình tối ưu:
#   - Windows/Linux có NVIDIA GPU + Docker GPU runtime -> CUDA GPU (docker-compose.gpu.yml)
#   - macOS / CPU-only                               -> Docker All-Core CPU (docker-compose.yml)

BENCH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BENCH_DIR"

MODE="auto"
ACTION="start"

usage() {
  cat <<'EOF'
Cách dùng: ./start.sh [TÙY CHỌN]

Tùy chọn:
  (mặc định)   Tự nhận diện GPU NVIDIA (CUDA) hoặc Docker All-Core CPU
  --auto       Tương đương mặc định
  --gpu        Ép bật chế độ NVIDIA CUDA GPU (docker-compose.gpu.yml)
  --cpu        Ép bật chế độ Docker All-Core CPU
  --status     Kiểm tra trạng thái các dịch vụ AI & Web hiện tại
  --stop       Dừng toàn bộ hệ thống (giữ nguyên dữ liệu volume)
  -h, --help   Hiển thị hướng dẫn này
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --auto) MODE="auto" ;;
    --gpu) MODE="gpu" ;;
    --cpu) MODE="cpu" ;;
    --status) ACTION="status" ;;
    --stop) ACTION="stop" ;;
    -h|--help) usage; exit 0 ;;
    *)
      echo "❌ Tham số không hợp lệ: $1"
      usage
      exit 1
      ;;
  esac
  shift
done

if [ "$ACTION" = "stop" ]; then
  exec "$BENCH_DIR/stop.sh"
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "❌ Không tìm thấy lệnh 'docker'. Vui lòng cài đặt Docker Desktop / Docker Engine."
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "❌ Docker daemon chưa chạy. Vui lòng mở Docker Desktop trước khi chạy ./start.sh."
  exit 1
fi

has_nvidia_gpu() {
  command -v nvidia-smi >/dev/null 2>&1 || return 1
  nvidia-smi -L >/dev/null 2>&1 || return 1
  docker info 2>/dev/null | grep -qiE 'nvidia|cdi' || return 1
  return 0
}

fetch_rag_health() {
  docker compose exec -T ai-rag-service curl -sf --max-time 3 http://127.0.0.1:8001/health 2>/dev/null || true
}

fetch_rag_from_backend() {
  docker compose exec -T backend curl -sf --max-time 3 http://ai-rag-service:8001/health 2>/dev/null || true
}

fetch_router_health() {
  docker compose exec -T ai-router-service curl -sf --max-time 3 http://127.0.0.1:8002/health 2>/dev/null \
    || docker compose exec -T backend curl -sf --max-time 3 http://ai-router-service:8002/health 2>/dev/null \
    || true
}

check_frontend_http() {
  docker compose exec -T frontend curl -sf --max-time 3 -o /dev/null -w "%{http_code}" -H "Host: logistics.local" http://127.0.0.1:8080/login 2>/dev/null || echo "000"
}

print_summary() {
  local mode_label="$1"
  local rag_json="$2"
  local router_json="$3"
  local frontend_code="$4"
  local backend_link="$5"

  RAG_HEALTH_JSON="$rag_json" ROUTER_HEALTH_JSON="$router_json" FRONTEND_HTTP="$frontend_code" BACKEND_LINK="$backend_link" MODE_LABEL="$mode_label" \
  docker compose exec -T -e RAG_HEALTH_JSON -e ROUTER_HEALTH_JSON -e FRONTEND_HTTP -e BACKEND_LINK -e MODE_LABEL backend python3 - <<'PY'
import json
import os

rag = json.loads(os.environ.get("RAG_HEALTH_JSON") or "{}")
router = json.loads(os.environ.get("ROUTER_HEALTH_JSON") or "{}")
hw = rag.get("hardware") or {}
rhw = router.get("hardware") or router

device = str(hw.get("device", "unknown")).upper()
if hw.get("cuda_name"):
    device = f"{device} ({hw['cuda_name']})"
threads = f"{hw.get('torch_threads', '?')}/{hw.get('cpu_count', '?')}"
r_device = str(rhw.get("device", "unknown")).upper()
r_threads = f"{rhw.get('torch_threads', '?')}/{rhw.get('cpu_count', '?')}"
redis_state = "Đang bật (Cache < 1.5s)" if rag.get("redis_connected") else "Không khả dụng"
fe_code = os.environ.get("FRONTEND_HTTP", "000")
be_link = os.environ.get("BACKEND_LINK", "FAIL")

print("")
print("══════════════════════════════════════════════════════════════")
print("  LOGISTICS AI COPILOT & DEEPRAG — HỆ THỐNG ĐÃ SẴN SÀNG")
print("══════════════════════════════════════════════════════════════")
print(f"  Chế độ Docker      : {os.environ.get('MODE_LABEL', '')}")
print(f"  ai-rag-service     : ready={rag.get('ready')} | Thiết bị: {device} | Luồng CPU: {threads}")
print(f"  Warm time / Models : {rag.get('load_seconds', '?')}s | {', '.join(rag.get('warm_models') or [])}")
print(f"  Snapshot / Profile : {rag.get('snapshot', '?')} / {rag.get('profile', '?')}")
print(f"  Redis Query Cache  : {redis_state}")
print(f"  ai-router-service  : model_loaded={router.get('model_loaded')} | Thiết bị: {r_device} | Luồng: {r_threads}")
print(f"  Kết nối nội bộ     : backend -> ai-rag-service ({be_link})")
print(f"  Giao diện Web      : http://localhost:2828 (HTTP {fe_code})")
print("──────────────────────────────────────────────────────────────")
print("  Kiểm tra trạng thái: ./start.sh --status")
print("  Dừng hệ thống      : ./stop.sh")
print("══════════════════════════════════════════════════════════════")
print("")
PY
}

if [ "$ACTION" = "status" ]; then
  rag_json="$(fetch_rag_health)"
  router_json="$(fetch_router_health)"
  fe_code="$(check_frontend_http)"
  be_json="$(fetch_rag_from_backend)"
  be_link="OK"
  if [ -z "$be_json" ]; then
    be_link="KHÔNG KẾT NỐI ĐƯỢC"
  fi
  if [ -z "$rag_json" ]; then
    echo "⚠️  ai-rag-service chưa phản hồi. Hãy chạy ./start.sh để khởi động hệ thống."
    docker compose ps || true
    exit 1
  fi
  detected_mode="Docker All-Core CPU (đang chạy)"
  if printf '%s' "$rag_json" | grep -qi '"cuda_available": *true'; then
    detected_mode="NVIDIA CUDA GPU (đang chạy)"
  fi
  print_summary "$detected_mode" "$rag_json" "$router_json" "$fe_code" "$be_link"
  exit 0
fi

SELECTED_MODE="$MODE"
if [ "$SELECTED_MODE" = "auto" ]; then
  if has_nvidia_gpu; then
    SELECTED_MODE="gpu"
  else
    SELECTED_MODE="cpu"
  fi
fi

if [ "$SELECTED_MODE" = "gpu" ]; then
  if ! has_nvidia_gpu; then
    echo "❌ Bạn đã chọn --gpu nhưng không phát hiện NVIDIA GPU + Docker NVIDIA runtime trên máy này."
    exit 1
  fi
  MODE_LABEL="NVIDIA CUDA GPU (docker-compose.yml + docker-compose.gpu.yml)"
  echo "🚀 [1/4] Phát hiện NVIDIA GPU — Khởi động stack ở chế độ CUDA GPU..."
  docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d
else
  MODE_LABEL="Docker All-Core CPU (docker-compose.yml · 100% Docker)"
  echo "🚀 [1/4] Khởi động 100% Docker (tự động tận dụng toàn bộ CPU cores)..."
  docker compose up -d
fi

echo "⏳ [2/4] Đang chờ ai-rag-service nạp BGE-M3 + Cascade (m3 & Qwen3)..."
RAG_JSON=""
for ((i=1; i<=90; i++)); do
  RAG_JSON="$(fetch_rag_health)"
  if [ -n "$RAG_JSON" ] && printf '%s' "$RAG_JSON" | grep -qE '"ready":[[:space:]]*true'; then
    break
  fi
  sleep 2
done

if [ -z "$RAG_JSON" ] || ! printf '%s' "$RAG_JSON" | grep -qE '"ready":[[:space:]]*true'; then
  echo "❌ ai-rag-service chưa sẵn sàng sau 180 giây. Xem log:"
  docker compose logs --tail 40 ai-rag-service || true
  exit 1
fi

echo "⏳ [3/4] Đang chờ ai-router-service & backend hoàn tất kết nối..."
ROUTER_JSON=""
for ((i=1; i<=30; i++)); do
  ROUTER_JSON="$(fetch_router_health)"
  if [ -n "$ROUTER_JSON" ] && printf '%s' "$ROUTER_JSON" | grep -qE '"model_loaded":[[:space:]]*true'; then
    break
  fi
  sleep 2
done

BACKEND_HEALTH=""
for ((i=1; i<=30; i++)); do
  BACKEND_HEALTH="$(fetch_rag_from_backend)"
  if [ -n "$BACKEND_HEALTH" ] && printf '%s' "$BACKEND_HEALTH" | grep -qE '"ready":[[:space:]]*true'; then
    break
  fi
  sleep 2
done

if [ -z "$BACKEND_HEALTH" ]; then
  echo "❌ backend chưa kết nối được tới ai-rag-service."
  docker compose ps || true
  exit 1
fi

FRONTEND_CODE="000"
for ((i=1; i<=15; i++)); do
  FRONTEND_CODE="$(check_frontend_http)"
  if [ "$FRONTEND_CODE" = "200" ]; then
    break
  fi
  sleep 2
done

echo "✅ [4/4] Toàn bộ hệ thống đã khởi động xong."
print_summary "$MODE_LABEL" "$RAG_JSON" "$ROUTER_JSON" "$FRONTEND_CODE" "OK"
