#!/usr/bin/env bash
set -euo pipefail

BENCH_DIR="/home/frappe/frappe-bench"
APP_PUB="$BENCH_DIR/apps/logistics_wizard/logistics_wizard/public"
SITE_NAME="${FRAPPE_SITE_NAME:-logistics.local}"

if [ -d "$APP_PUB" ]; then
  rm -rf "$BENCH_DIR/assets/logistics_wizard"
  ln -s "$APP_PUB" "$BENCH_DIR/assets/logistics_wizard"

  python3 - <<'PY'
import json
import os

assets_dir = "/home/frappe/frappe-bench/assets"
dist_dir = "/home/frappe/frappe-bench/apps/logistics_wizard/logistics_wizard/public/dist"

for fname, subdirs, prefix in (
    ("assets.json", ("js", "css"), ""),
    ("assets-rtl.json", ("css-rtl",), "rtl_"),
):
    jpath = os.path.join(assets_dir, fname)
    data = {}
    if os.path.exists(jpath):
        with open(jpath) as f:
            data = json.load(f)
    for k in list(data.keys()):
        if "logistics_wizard" in str(data[k]):
            del data[k]
    for subdir in subdirs:
        subpath = os.path.join(dist_dir, subdir)
        if not os.path.isdir(subpath):
            continue
        files = sorted(
            (f for f in os.listdir(subpath) if not f.endswith(".map") and len(f.rsplit(".", 2)) == 3),
            key=lambda f: os.path.getmtime(os.path.join(subpath, f)),
        )
        for f in files:
            parts = f.rsplit(".", 2)
            base_name = parts[0] + "." + parts[2]
            data[prefix + base_name] = f"/assets/logistics_wizard/dist/{subdir}/{f}"
    with open(jpath, "w") as f:
        json.dump(data, f, indent=4)
PY
fi

if [ "${1:-}" = "--clear-cache" ]; then
  (cd "$BENCH_DIR" && bench --site "$SITE_NAME" clear-cache) >/dev/null 2>&1 || true
  (
    cd "$BENCH_DIR/sites"
    "$BENCH_DIR/env/bin/python3" - <<PY
import frappe
try:
    frappe.init(site="$SITE_NAME")
    frappe.connect()
    frappe.cache.delete_value("assets_json", shared=True)
finally:
    try:
        frappe.destroy()
    except Exception:
        pass
PY
  ) >/dev/null 2>&1 || true
fi
