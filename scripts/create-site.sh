#!/bin/bash
# create-site.sh
# This script is run by the "create-site" service container on first boot.
#
# ROOT CAUSE OF CSS 404:
#   bench build creates SYMLINKS in sites/assets/<app> -> apps/<app>/../public
#   These symlinks are stored IN THE VOLUME but point to the CONTAINER's
#   local filesystem paths. So the frontend container follows its OWN symlink
#   to ITS OWN copy of apps/ in its own image layer - not where bench build ran.
#   Result: bench build's built dist/ files are invisible to other containers.
#
# FIX: After bench build, copy dist/ files as REAL FILES into the volume at
#   sites/assets/logistics_wizard/dist/ (by removing the symlink first).
#   Also merge assets.json properly in the volume.
#
# IDEMPOTENT: skips site creation if site already exists.

set -e

SITE_NAME="${FRAPPE_SITE_NAME:-logistics.local}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-admin}"
MARIADB_ROOT_PASSWORD="${MARIADB_ROOT_PASSWORD:-admin}"
BENCH_DIR="/home/frappe/frappe-bench"

echo ">>> Checking if site '$SITE_NAME' already exists..."

if bench --site "$SITE_NAME" list-apps > /dev/null 2>&1; then
    echo ">>> Site '$SITE_NAME' already exists. Skipping site creation."
    echo ">>> Running bench migrate to sync DocTypes and Pages..."
    bench --site "$SITE_NAME" migrate || true
    $BENCH_DIR/env/bin/python3 -c "
import frappe, os
sites_dir = '$BENCH_DIR/sites'
if os.path.exists(sites_dir): os.chdir(sites_dir)
try:
    frappe.init(site='$SITE_NAME')
    frappe.connect()
    from frappe.modules.import_file import import_file_by_path
    app_path = frappe.get_app_path('logistics_wizard')
    items_to_sync = [
        ('page', 'shipment_tracking_hub', 'shipment_tracking_hub.json'),
        ('page', 'executive_dashboard', 'executive_dashboard.json'),
        ('page', 'trade_case_overview', 'trade_case_overview.json'),
        ('page', 'logistics_ai_copilot', 'logistics_ai_copilot.json'),
        ('page', 'trade_cost_dashboard', 'trade_cost_dashboard.json'),
        ('page', 'rag_admin_center', 'rag_admin_center.json'),
        ('page', 'rag_knowledge_base', 'rag_knowledge_base.json'),
        ('report', 'shipment_delay_and_carrier_performance', 'shipment_delay_and_carrier_performance.json'),
        ('report', 'trade_document_readiness_audit', 'trade_document_readiness_audit.json'),
        ('report', 'customs_clearance_sla_performance', 'customs_clearance_sla_performance.json'),
        ('report', 'import_landed_cost_variance', 'import_landed_cost_variance.json'),
        ('report', 'export_profitability_and_logistics_cost', 'export_profitability_and_logistics_cost.json'),
        ('report', 'trade_exception_and_action_audit', 'trade_exception_and_action_audit.json'),
        ('workspace', 'logistics_wizard', 'logistics_wizard.json')
    ]
    for sub in items_to_sync:
        f_path = os.path.join(app_path, *sub)
        if os.path.exists(f_path):
            import_file_by_path(f_path, force=True)
            print(f'>>> Registered {sub[-1]} successfully.')
    frappe.db.commit()
except Exception as e:
    print('>>> Page/Workspace sync error:', e)
" || true
else
    echo ">>> Creating site '$SITE_NAME'..."
    bench new-site "$SITE_NAME" \
        --mariadb-root-password "$MARIADB_ROOT_PASSWORD" \
        --admin-password "$ADMIN_PASSWORD" \
        --no-mariadb-socket

    echo ">>> Installing ERPNext..."
    bench --site "$SITE_NAME" install-app erpnext

    echo ">>> Installing logistics_wizard..."
    bench --site "$SITE_NAME" install-app logistics_wizard

    BACKUP_SQL="$BENCH_DIR/backups/latest/database.sql.gz"
    BACKUP_PUB="$BENCH_DIR/backups/latest/files.tar"
    BACKUP_PRIV="$BENCH_DIR/backups/latest/private-files.tar"

    if [ -f "$BACKUP_SQL" ]; then
        echo ">>> Found database snapshot in backups/latest/. Restoring snapshot..."
        RESTORE_ARGS="--mariadb-root-password $MARIADB_ROOT_PASSWORD --force"
        [ -f "$BACKUP_PUB" ] && RESTORE_ARGS="$RESTORE_ARGS --with-public-files $BACKUP_PUB"
        [ -f "$BACKUP_PRIV" ] && RESTORE_ARGS="$RESTORE_ARGS --with-private-files $BACKUP_PRIV"
        bench --site "$SITE_NAME" restore "$BACKUP_SQL" $RESTORE_ARGS
        bench --site "$SITE_NAME" migrate
    else
        echo ">>> Seeding initial procurement data (Apple Inc. Air/Ocean, Landed Cost)..."
        PROCUREMENT_SCRIPT="$BENCH_DIR/scripts/generate_procurement_data.py"
        [ ! -f "$PROCUREMENT_SCRIPT" ] && PROCUREMENT_SCRIPT="$BENCH_DIR/generate_procurement_data.py"
        (cd "$BENCH_DIR/sites" && $BENCH_DIR/env/bin/python3 "$PROCUREMENT_SCRIPT") || true
    fi
fi

# Ensure demo data exists if site was already created but empty
$BENCH_DIR/env/bin/python3 -c "
import os, sys
sites_dir = '$BENCH_DIR/sites'
if os.path.exists(sites_dir): os.chdir(sites_dir)
import frappe
try:
    frappe.init(site='$SITE_NAME')
    frappe.connect()
    count = frappe.db.count('Purchase Order')
    if count == 0:
        print('EMPTY')
    else:
        print('FOUND_' + str(count))
except Exception as e:
    print('ERROR: ' + str(e))
" > /tmp/po_status.txt 2>/dev/null || true

PO_STATUS=$(cat /tmp/po_status.txt 2>/dev/null || echo "ERROR")
if [ "$PO_STATUS" = "EMPTY" ]; then
    echo ">>> No purchase orders found. Seeding initial procurement data..."
    PROCUREMENT_SCRIPT="$BENCH_DIR/scripts/generate_procurement_data.py"
    [ ! -f "$PROCUREMENT_SCRIPT" ] && PROCUREMENT_SCRIPT="$BENCH_DIR/generate_procurement_data.py"
    (cd "$BENCH_DIR/sites" && $BENCH_DIR/env/bin/python3 "$PROCUREMENT_SCRIPT") || true
else
    echo ">>> Purchase orders status: $PO_STATUS."
fi

# Ensure Trade Cases and Trade Cost Sheets exist
echo ">>> Ensuring Trade Cases and Trade Cost Sheets are seeded..."
TRADE_CASE_SCRIPT="$BENCH_DIR/scripts/seed_trade_cases_and_costing.py"
if [ -f "$TRADE_CASE_SCRIPT" ]; then
    (cd "$BENCH_DIR/sites" && $BENCH_DIR/env/bin/python3 "$TRADE_CASE_SCRIPT") || true
fi

echo ">>> Ensuring E2E Demo Scenarios (Import/Export IMP-*/EXP-*) are seeded..."
bench --site "$SITE_NAME" execute logistics_wizard.seed_demo_scenarios.seed_all_demo_scenarios || true

echo ">>> Ensuring Demo Data Readiness (P0+P1: dept users, HS/Yellow lane, 77 PDFs, LCV/Export SI, dynamic dates)..."
PREPARE_DEMO_SCRIPT="$BENCH_DIR/scripts/prepare_demo_data.py"
if [ -f "$PREPARE_DEMO_SCRIPT" ]; then
    (cd "$BENCH_DIR/sites" && $BENCH_DIR/env/bin/python3 "$PREPARE_DEMO_SCRIPT") || true
fi

echo ">>> Building JS/CSS assets for logistics_wizard..."
bench build --app logistics_wizard

# ─── KEY FIX: Materialize sites/assets & copy built dist/ as REAL files into volume ───
# Frappe v16 bench build may link sites/assets -> ../assets (container-local layer).
# Materializing sites/assets into the shared `sites` volume guarantees frontend Nginx sees fresh bundles.
if [ -L "$BENCH_DIR/sites/assets" ]; then
    rm "$BENCH_DIR/sites/assets"
    mkdir -p "$BENCH_DIR/sites/assets"
    cp -a "$BENCH_DIR/assets/." "$BENCH_DIR/sites/assets/"
fi
DIST_SRC="$BENCH_DIR/apps/logistics_wizard/logistics_wizard/public"
DIST_DEST="$BENCH_DIR/sites/assets/logistics_wizard"

echo ">>> Replacing symlink with real dir in volume at $DIST_DEST ..."
# Remove the symlink that bench build created in the volume
if [ -L "$DIST_DEST" ]; then
    rm "$DIST_DEST"
    echo "    Symlink removed."
fi

# Create the real directory and copy ALL public files (css, js, images, dist/)
mkdir -p "$DIST_DEST"
cp -rf "$DIST_SRC/." "$DIST_DEST/"
echo "    Copied all public/ files to $DIST_DEST/"

# ─── Merge assets.json into volume ────────────────────────────────────────
echo ">>> Merging assets.json & assets-rtl.json into volume..."
python3 - << 'PYEOF'
import json, os, shutil

bench_dir = "/home/frappe/frappe-bench"
dest_json  = f"{bench_dir}/sites/assets/assets.json"
dest_rtlj  = f"{bench_dir}/sites/assets/assets-rtl.json"
src_json   = f"{bench_dir}/assets/assets.json"

dest = {}
if os.path.exists(dest_json):
    with open(dest_json) as f:
        dest = json.load(f)

if os.path.exists(src_json):
    with open(src_json) as f:
        src = json.load(f)
    for k, v in src.items():
        if "logistics_wizard" not in v:
            dest[k] = v

# Purge stale logistics_wizard entries whose target hash file does not exist on disk
for k in list(dest.keys()):
    if "logistics_wizard" in dest[k]:
        target_rel = dest[k].lstrip("/")
        if not os.path.exists(os.path.join(bench_dir, "sites", target_rel)):
            del dest[k]

dest_rtl = {}
if os.path.exists(dest_rtlj):
    with open(dest_rtlj) as f:
        dest_rtl = json.load(f)
    for k in list(dest_rtl.keys()):
        if "logistics_wizard" in dest_rtl[k]:
            del dest_rtl[k]

# Dynamic scan of newly built dist folder (js, css -> assets.json; css-rtl -> assets-rtl.json)
dist_dir = f"{bench_dir}/sites/assets/logistics_wizard/dist"
for subdir in ["js", "css", "css-rtl"]:
    subpath = os.path.join(dist_dir, subdir)
    if not os.path.isdir(subpath):
        continue
    # Pick the newest hashed bundle file per base_name in case older hashes exist
    candidates = sorted(
        (f for f in os.listdir(subpath) if not f.endswith(".map") and len(f.rsplit(".", 2)) == 3),
        key=lambda f: os.path.getmtime(os.path.join(subpath, f)),
    )
    for f in candidates:
        parts = f.rsplit(".", 2)
        base_name = parts[0] + "." + parts[2]
        url_path = f"/assets/logistics_wizard/dist/{subdir}/{f}"
        if subdir == "css-rtl":
            dest_rtl["rtl_" + base_name] = url_path
        else:
            dest[base_name] = url_path
        # Also create an unhashed copy as fallback
        unhashed_file = os.path.join(path := subpath, base_name)
        try:
            shutil.copyfile(os.path.join(path, f), unhashed_file)
        except Exception:
            pass

with open(dest_json, "w") as f:
    json.dump(dest, f, indent=4)
with open(dest_rtlj, "w") as f:
    json.dump(dest_rtl, f, indent=4)

lw = [(k, v) for k, v in dest.items() if "logistics_wizard" in v]
for k, v in lw:
    print(f"  assets.json: {k} -> {v}")
lw_rtl = [(k, v) for k, v in dest_rtl.items() if "logistics_wizard" in v]
for k, v in lw_rtl:
    print(f"  assets-rtl.json: {k} -> {v}")
PYEOF

echo ">>> Clearing cache (including shared assets_json)..."
bench --site "$SITE_NAME" clear-cache
$BENCH_DIR/env/bin/python3 -c "
import os
sites_dir = '$BENCH_DIR/sites'
if os.path.exists(sites_dir): os.chdir(sites_dir)
import frappe
try:
    frappe.init(site='$SITE_NAME')
    frappe.connect()
    frappe.cache.delete_value('assets_json', shared=True)
except Exception:
    pass
" || true

echo ""
echo ">>> ✅ Setup complete! Site '$SITE_NAME' is ready."
echo ">>> Access at: http://localhost:2828 | Login: Administrator / $ADMIN_PASSWORD"
