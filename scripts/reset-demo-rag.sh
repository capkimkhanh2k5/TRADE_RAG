#!/usr/bin/env bash
set -euo pipefail

# Reset DeepRAG ve trang thai sach goc (snapshot 18bb51f94f63a6e2d17561dd, CHUA CO Chuong 91 Demo)
# Giup demo lai tu dau quy trinh Upload TT31_Chuong_91_Dong_Ho_Demo.docx -> Staging -> Atomic Hot Reload.
#
# Cach dung:
#   ./scripts/reset-demo-rag.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

DUMP_NAME="${1:-hs_rag_18bb51f9.dump}"
HOST_DUMP_PATH="backups/rag/$DUMP_NAME"

if [[ ! -f "$HOST_DUMP_PATH" ]]; then
  echo "[LOI] Khong tim thay file dump tai: $REPO_ROOT/$HOST_DUMP_PATH" >&2
  echo "      Vui long tai hs_rag_18bb51f9.dump tu Release/Drive cua nhom dat vao backups/rag/." >&2
  exit 1
fi

echo ">>> [1/4] Khoi phuc schema rag & do thi Apache AGE tu $HOST_DUMP_PATH..."
bash "$SCRIPT_DIR/restore-rag-db.sh" "$DUMP_NAME"

echo ">>> [2/4] Xoa sach Redis Query Cache (redis-cache DB 1: deeprag:*)..."
docker compose up -d redis-cache >/dev/null
docker compose exec -T redis-cache redis-cli -n 1 FLUSHDB

echo ">>> [3/4] Hot-reload ai-rag-service (:8001) de nap lai snapshot sach..."
if [[ -z "$(docker compose ps -q ai-rag-service 2>/dev/null || true)" ]]; then
  docker compose up -d ai-rag-service >/dev/null
fi
docker compose exec -T ai-rag-service python - <<'PY'
import time, urllib.request, json
for _ in range(12):
    try:
        req = urllib.request.Request("http://127.0.0.1:8001/reload", data=b"{}", method="POST", headers={"Content-Type": "application/json"})
        res = json.loads(urllib.request.urlopen(req, timeout=90).read().decode())
        print("  Reload response:", res)
        break
    except Exception as exc:
        print("  Waiting ai-rag-service...", exc)
        time.sleep(5)

health = json.loads(urllib.request.urlopen("http://127.0.0.1:8001/health", timeout=15).read().decode())
print(f"  Health: status={health.get('status')} | ready={health.get('ready')} | snapshot={health.get('snapshot')} | redis={health.get('redis_connected')}")
if not health.get("ready"):
    raise SystemExit("ai-rag-service chua ready sau reload!")
PY

echo ">>> [4/4] Xac minh trang thai sach (KHONG co Chuong 91 Dong Ho trong KB & Staging)..."
docker compose exec -T postgres sh -c 'psql -U "${POSTGRES_USER:-rag}" -d "${POSTGRES_DB:-hs_rag}" -c "
SELECT snapshot AS active_snapshot, profile FROM rag.active;
SELECT count(*) AS total_chunks FROM rag.chunks;
SELECT count(*) AS ch91_tariff_chunks FROM rag.chunks WHERE (chapter = '\''91'\'' OR code LIKE '\''91%'\'' OR source_text ILIKE '\''%9101%'\'' OR source_text ILIKE '\''%9102%'\'') AND COALESCE(dataset, '\'''\'') <> '\''scope'\'';
SELECT count(*) AS staged_documents_cnt FROM rag.staged_documents;
SELECT count(*) AS staged_chunks_cnt FROM rag.staged_chunks;
SELECT count(*) AS approved_snapshots_cnt FROM rag.approved_snapshots;
"'
REDIS_KEYS="$(docker compose exec -T redis-cache redis-cli -n 1 DBSIZE | tr -d '\r')"
echo "  Redis DB 1 keys remaining: $REDIS_KEYS"
echo ""
echo "✅ DeepRAG da duoc reset ve trang thai sach (CHUA CO TT31 Chuong 91 Demo) — san sang demo nap DOCX + Hot Reload!"
