#!/usr/bin/env bash
set -euo pipefail

# Dong bo bo du lieu Demo chuan (ERPNext + Logistics Wizard + Tuy chon DeepRAG)
# Su dung:
#   ./scripts/sync-demo-data.sh                # Khoi phuc tu backups/latest (khuyen nghi khi muon ep ghi de DB)
#   ./scripts/sync-demo-data.sh --with-rag     # Dong bo ca ERPNext + reset DeepRAG sach (chua co Chuong 91)
#   ./scripts/sync-demo-data.sh --seed-only    # Chay lai chuoi seed + prepare_demo_data.py tren DB hien co
#   ./scripts/sync-demo-data.sh --export       # Xuat snapshot chuan moi tu may dang chay ra backups/latest/

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

SITE_NAME="${SITE_NAME:-logistics.local}"
DB_ROOT_PASSWORD="${DB_ROOT_PASSWORD:-admin}"
SNAPSHOT_DIR="$REPO_ROOT/backups/latest"

MODE="restore"
WITH_RAG=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --export)
      MODE="export"
      shift
      ;;
    --seed-only)
      MODE="seed"
      shift
      ;;
    --from-snapshot)
      MODE="restore"
      shift
      ;;
    --with-rag)
      WITH_RAG=1
      shift
      ;;
    -h|--help)
      cat <<'USAGE'
Dong bo du lieu Demo chuan cho thanh vien (macOS / Linux)

Cach dung:
  ./scripts/sync-demo-data.sh                Khoi phuc snapshot ERPNext chuan tu backups/latest/
  ./scripts/sync-demo-data.sh --with-rag     Khoi phuc ERPNext + reset DeepRAG ve trang thai sach (chua co Chuong 91)
  ./scripts/sync-demo-data.sh --seed-only    Chay seed Python idempotent + prepare_demo_data.py truc tiep
  ./scripts/sync-demo-data.sh --export       Xuat snapshot ERPNext sach (database.sql.gz + files.tar) vao backups/latest/
USAGE
      exit 0
      ;;
    *)
      echo "[LOI] Tham so khong hop le: $1" >&2
      exit 1
      ;;
  esac
done

verify_erp_data() {
  echo ">>> [VERIFY] Kiem tra nhanh do bao phu du lieu ERPNext & Logistics Wizard..."
  docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python - <<PY
import os, frappe
os.chdir("/home/frappe/frappe-bench/sites")
frappe.init(site="${SITE_NAME}")
frappe.connect()
tds = frappe.get_all("Trade Document", filters={"file_url": ["is", "set"]}, fields=["file_url"])
broken = sum(1 for d in tds if not os.path.exists(frappe.get_site_path("public", d.file_url.lstrip("/"))))
lanes = {}
for row in frappe.get_all("Customs Declaration", fields=["customs_lane"]):
    lanes[row.customs_lane] = lanes.get(row.customs_lane, 0) + 1
print(f"  - Trade Cases       : {frappe.db.count('Trade Case')}")
print(f"  - Trade Documents   : {frappe.db.count('Trade Document')} (file_url={len(tds)}, broken_404={broken})")
print(f"  - Customs Lanes     : {lanes}")
print(f"  - System Users      : {frappe.db.count('User', {'user_type': 'System User', 'enabled': 1})}")
print(f"  - LCV Submitted     : {frappe.db.count('Landed Cost Voucher', {'docstatus': 1})}")
print(f"  - Sales Inv Submit  : {frappe.db.count('Sales Invoice', {'docstatus': 1})}")
print(f"  - Shipment Tracking : {frappe.db.count('Shipment Tracking')}")
print(f"  - Open/Esc Except.  : {frappe.db.count('Shipment Exception', {'status': ['in', ['Open', 'Escalated']]})}")
PY
}

ensure_backend_running() {
  if [[ -z "$(docker compose ps -q backend 2>/dev/null || true)" ]]; then
    echo ">>> Khoi dong stack Docker..."
    docker compose up -d db redis-cache redis-queue backend frontend websocket queue-short queue-long >/dev/null
    sleep 8
  fi
}

ensure_backend_running

if [[ "$MODE" == "export" ]]; then
  echo ">>> [EXPORT 1/3] Sao luu database & public files tu site '$SITE_NAME'..."
  docker compose exec -T backend bench --site "$SITE_NAME" backup --with-files
  mkdir -p "$SNAPSHOT_DIR"
  BACKEND_CID="$(docker compose ps -q backend)"
  LATEST_SQL="$(docker compose exec -T backend bash -c "ls -t sites/${SITE_NAME}/private/backups/*-database.sql.gz | head -n 1" | tr -d '\r')"
  LATEST_PUB="$(docker compose exec -T backend bash -c "ls -t sites/${SITE_NAME}/private/backups/*-files.tar | grep -v -- '-private-files\\.tar$' | head -n 1" | tr -d '\r')"
  docker cp "${BACKEND_CID}:/home/frappe/frappe-bench/${LATEST_SQL}" "$SNAPSHOT_DIR/database.sql.gz"
  if [[ -n "$LATEST_PUB" ]]; then
    docker cp "${BACKEND_CID}:/home/frappe/frappe-bench/${LATEST_PUB}" "$SNAPSHOT_DIR/files.tar"
  fi
  cat > "$SNAPSHOT_DIR/backup_info.txt" <<EOF
site=${SITE_NAME}
updated_at=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
source_sql=$(basename "$LATEST_SQL")
source_files=$(basename "${LATEST_PUB:-none}")
description=Clean Demo ERP Snapshot (P0+P1 ready, 0 broken file_urls, 5 dept users, LCV+Export SI, dynamic dates)
EOF
  echo ">>> [EXPORT 2/3] Da xuat snapshot vao: $SNAPSHOT_DIR"
  ls -lh "$SNAPSHOT_DIR"
  echo ">>> [EXPORT 3/3] Kiem tra chi so tren snapshot hien tai:"
  verify_erp_data
  exit 0
fi

if [[ "$MODE" == "restore" ]]; then
  if [[ ! -f "$SNAPSHOT_DIR/database.sql.gz" ]]; then
    echo "[CANH BAO] Khong tim thay $SNAPSHOT_DIR/database.sql.gz -> Tu dong chuyen sang che do --seed-only."
    MODE="seed"
  else
    echo ">>> [1/5] Dang nap snapshot tu backups/latest/..."
    BACKEND_CID="$(docker compose ps -q backend)"
    docker compose exec -T backend mkdir -p /tmp/demo_restore
    docker cp "$SNAPSHOT_DIR/database.sql.gz" "${BACKEND_CID}:/tmp/demo_restore/database.sql.gz"
    RESTORE_FLAGS="--mariadb-root-password ${DB_ROOT_PASSWORD} --force"
    if [[ -f "$SNAPSHOT_DIR/files.tar" ]]; then
      docker cp "$SNAPSHOT_DIR/files.tar" "${BACKEND_CID}:/tmp/demo_restore/files.tar"
      RESTORE_FLAGS="$RESTORE_FLAGS --with-public-files /tmp/demo_restore/files.tar"
    fi
    echo ">>> [2/5] Dang ghi de MariaDB & public/files cho site '$SITE_NAME'..."
    docker compose exec -T backend bash -c "bench --site '$SITE_NAME' restore /tmp/demo_restore/database.sql.gz $RESTORE_FLAGS"
    docker compose exec -T backend rm -rf /tmp/demo_restore

    echo ">>> [3/5] Dang chay bench migrate & cap nhat moc ngay demo (today/30d/all)..."
    docker compose exec -T backend bench --site "$SITE_NAME" migrate
    docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python - < "$REPO_ROOT/scripts/prepare_demo_data.py"

    echo ">>> [4/5] Dang xoa cache he thong..."
    docker compose exec -T backend bench --site "$SITE_NAME" clear-cache
  fi
fi

if [[ "$MODE" == "seed" ]]; then
  echo ">>> [SEED 1/4] Chay seed cơ ban (nếu tồn tại)..."
  if [[ -f "$REPO_ROOT/scripts/seed_trade_cases_and_costing.py" ]]; then
    docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python - < "$REPO_ROOT/scripts/seed_trade_cases_and_costing.py" || true
  fi
  echo ">>> [SEED 2/4] Chay seed_all_demo_scenarios (IMP-2026-0004, IMP-2026-0005, ...)..."
  docker compose exec -T backend bench --site "$SITE_NAME" execute logistics_wizard.seed_demo_scenarios.seed_all_demo_scenarios
  echo ">>> [SEED 3/4] Chay prepare_demo_data.py (P0 + P1 idempotent)..."
  docker compose exec -T backend /home/frappe/frappe-bench/env/bin/python - < "$REPO_ROOT/scripts/prepare_demo_data.py"
  echo ">>> [SEED 4/4] Dang chay migrate & clear-cache..."
  docker compose exec -T backend bench --site "$SITE_NAME" migrate
  docker compose exec -T backend bench --site "$SITE_NAME" clear-cache
fi

echo ">>> [5/5] Xac minh du lieu sau dong bo:"
verify_erp_data

if [[ "$WITH_RAG" -eq 1 ]]; then
  echo ""
  echo ">>> [RAG] Dang reset DeepRAG ve trang thai sach (chua co Chuong 91)..."
  bash "$SCRIPT_DIR/reset-demo-rag.sh"
fi

echo ""
echo "✅ DONG BO DU LIEU DEMO THANH CONG! Dang nhap http://localhost:2828 voi capkimkhanh@gmail.com (hoac Administrator)."
