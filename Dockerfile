FROM frappe/erpnext:v16

USER root

# Copy the site-creation script and demo data generators
COPY scripts/create-site.sh /home/frappe/frappe-bench/create-site.sh
COPY scripts/generate_procurement_data.py /home/frappe/frappe-bench/generate_procurement_data.py
COPY scripts/seed_trade_cases_and_costing.py /home/frappe/frappe-bench/scripts/seed_trade_cases_and_costing.py
RUN chmod +x /home/frappe/frappe-bench/create-site.sh && \
    chown 1000:0 /home/frappe/frappe-bench/create-site.sh /home/frappe/frappe-bench/generate_procurement_data.py /home/frappe/frappe-bench/scripts/seed_trade_cases_and_costing.py

USER frappe

# Copy custom app and AI RAG service code into the image
COPY --chown=1000:0 apps/logistics_wizard /home/frappe/frappe-bench/apps/logistics_wizard
COPY --chown=1000:0 apps/ai_service /home/frappe/frappe-bench/ai_service

# Install the app + RAG DB/DOCX runtime dependencies into the Python virtual environment
RUN cd /home/frappe/frappe-bench && \
    ./env/bin/pip install -q -U -e ./apps/logistics_wizard "psycopg[binary]" pgvector numpy python-docx

# ─── Build assets and bake into image ──────────────────────────────────────
# NOTE: frappe/erpnext:v16 declares VOLUME /home/frappe/frappe-bench/sites,
# so sites/apps.txt and sites/assets changes do not persist across separate RUN layers.
# Perform apps.txt registration, sites/assets linking, bench build, and copying
# into /home/frappe/frappe-bench/assets in a single RUN layer.
# Also keep a minimal bench build cannot update assets.json during docker build
# because there is no Redis available, so update BAKED assets.json directly.
RUN cd /home/frappe/frappe-bench && \
    printf "\nlogistics_wizard\n" >> /home/frappe/frappe-bench/sites/apps.txt && \
    sed -i '/^$/d' /home/frappe/frappe-bench/sites/apps.txt && \
    ln -sfn /home/frappe/frappe-bench/assets /home/frappe/frappe-bench/sites/assets && \
    bench build --app logistics_wizard && \
    BAKED=/home/frappe/frappe-bench/assets && \
    APP_PUBLIC=/home/frappe/frappe-bench/apps/logistics_wizard/logistics_wizard/public && \
    if [ -L "$BAKED/logistics_wizard" ]; then rm -f "$BAKED/logistics_wizard"; fi && \
    mkdir -p "$BAKED/logistics_wizard" && \
    cp -rf "$APP_PUBLIC/." "$BAKED/logistics_wizard/" && \
    test -d "$BAKED/logistics_wizard/dist/js" && \
    python3 - << 'PYEOF'
import json, os, glob, shutil

baked = "/home/frappe/frappe-bench/assets"
assets_json_path = baked + "/assets.json"
assets_rtl_json_path = baked + "/assets-rtl.json"

# Scan the built dist directories for hashed files
dist_base = baked + "/logistics_wizard/dist"

new_entries = {}
new_rtl_entries = {}

for subdir in ["js", "css", "css-rtl"]:
    path = os.path.join(dist_base, subdir)
    if not os.path.isdir(path):
        continue
    for f in os.listdir(path):
        if f.endswith(".map"):
            continue
        parts = f.rsplit(".", 2)
        if len(parts) == 3:
            base_name = parts[0] + "." + parts[2]
            url_path = f"/assets/logistics_wizard/dist/{subdir}/{f}"
            if subdir == "css-rtl":
                new_rtl_entries["rtl_" + base_name] = url_path
            else:
                new_entries[base_name] = url_path
            
            # Create unhashed fallback copy in dist/subdir
            unhashed_file = os.path.join(path, base_name)
            if not os.path.exists(unhashed_file):
                try:
                    shutil.copyfile(os.path.join(path, f), unhashed_file)
                except Exception:
                    pass
            print(f"  {base_name} -> {url_path}")

# Load existing assets.json and merge
if os.path.exists(assets_json_path):
    with open(assets_json_path) as f:
        data = json.load(f)
    data.update(new_entries)
    with open(assets_json_path, "w") as f:
        json.dump(data, f, indent=4)

if os.path.exists(assets_rtl_json_path):
    with open(assets_rtl_json_path) as f:
        rtl_data = json.load(f)
    rtl_data.update(new_rtl_entries)
    with open(assets_rtl_json_path, "w") as f:
        json.dump(rtl_data, f, indent=4)

print(f"Updated assets.json with {len(new_entries)} entries and unhashed fallbacks")
PYEOF
