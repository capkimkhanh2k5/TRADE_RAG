"""Host-side orchestration shared by the Bash and PowerShell demo commands."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
BENCH = "/home/frappe/frappe-bench"
PYTHON = f"{BENCH}/env/bin/python"
DUMP_NAME = "hs_rag_18bb51f9.dump"
RAG_SNAPSHOT = "18bb51f94f63a6e2d17561dd"
SNAPSHOT_FILES = ("database.sql.gz", "files.tar", "private-files.tar")
ERP_SEED_SCRIPTS = ("seed_trade_cases_and_costing.py", "run_demo_scenarios.py", "prepare_demo_data.py")


def compose(*args, **kwargs):
    return subprocess.run(["docker", "compose", *args], cwd=ROOT, check=True, **kwargs)


def backend(*args, **kwargs):
    return compose("exec", "-T", "-w", f"{BENCH}/sites", "backend", *args, **kwargs)


def container_id(service):
    return compose("ps", "-q", service, capture_output=True, text=True).stdout.strip()


def container_script(filename, site, *args):
    with (SCRIPTS / filename).open("rb") as source:
        compose(
            "exec", "-T", "-w", f"{BENCH}/sites", "-e", f"FRAPPE_SITE_NAME={site}",
            "backend", PYTHON, "-", *args, stdin=source,
        )


def copy(source, target):
    subprocess.run(["docker", "cp", source, target], cwd=ROOT, check=True)


def require_file(path):
    if not path.is_file() or not path.stat().st_size:
        raise FileNotFoundError(f"Missing or empty demo snapshot file: {path}")


def postgres(*args, **kwargs):
    return compose("exec", "-T", "postgres", *args, **kwargs)


def rag_sql(*args, **kwargs):
    return postgres(
        "sh", "-ec", 'exec psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" "$@"',
        "psql", *args, **kwargs,
    )


def check_rag_dump(name):
    if "/" in name or "\\" in name:
        raise ValueError("The RAG dump must be a filename under backups/rag")
    require_file(ROOT / "backups" / "rag" / name)
    compose("up", "-d", "--wait", "postgres")
    postgres("pg_restore", "--list", f"/rag-backups/{name}", stdout=subprocess.DEVNULL)


def reset_rag(name):
    print(">>> Restoring the DeepRAG database and Apache AGE graph.", flush=True)
    postgres(
        "sh", "-ec",
        """
        stage=$(mktemp -d)
        trap 'rm -rf "$stage"' EXIT
        pg_restore --no-owner --no-privileges -f "$stage/restore.sql" "$1"
        psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" --single-transaction \
          -c 'CREATE EXTENSION IF NOT EXISTS vector; CREATE EXTENSION IF NOT EXISTS unaccent;
              CREATE EXTENSION IF NOT EXISTS age CASCADE; DROP SCHEMA IF EXISTS rag CASCADE;' \
          -f "$stage/restore.sql" > /dev/null
        """,
        "restore-rag", f"/rag-backups/{name}",
    )
    rag_sql("-c", """
        LOAD 'age';
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM ag_catalog.ag_graph WHERE name = 'customs_tariff_graph') THEN
                PERFORM ag_catalog.drop_graph('customs_tariff_graph', true);
            END IF;
        END $$;
    """, stdout=subprocess.DEVNULL)
    rag_sql("-f", "/rag-sql/002_apache_age_schema.sql", stdout=subprocess.DEVNULL)
    rag_sql("-f", "/rag-sql/003_customs_graph_age_data.sql", stdout=subprocess.DEVNULL)

    state = json.loads(rag_sql("-Atc", """
        SELECT json_build_object(
            'snapshot', (SELECT snapshot FROM rag.active),
            'chunks', (SELECT count(*) FROM rag.chunks),
            'chapter_91', (SELECT count(*) FROM rag.chunks
                WHERE (chapter = '91' OR code LIKE '91%') AND COALESCE(dataset, '') <> 'scope'),
            'staged_documents', (SELECT count(*) FROM rag.staged_documents),
            'staged_chunks', (SELECT count(*) FROM rag.staged_chunks),
            'approved_snapshots', (SELECT count(*) FROM rag.approved_snapshots)
        );
    """, capture_output=True, text=True).stdout)
    if (
        state["snapshot"] != RAG_SNAPSHOT or not state["chunks"] or
        any(state[key] for key in ("chapter_91", "staged_documents", "staged_chunks", "approved_snapshots"))
    ):
        raise ValueError(f"DeepRAG did not restore the expected demo baseline: {state}")

    compose("up", "-d", "--wait", "redis-cache")
    compose("exec", "-T", "redis-cache", "redis-cli", "-n", "1", "FLUSHDB")
    if not container_id("ai-rag-service"):
        compose("up", "-d", "--wait", "ai-rag-service")
    compose("exec", "-T", "ai-rag-service", "python", "-c", """
import json
import sys
from urllib.request import Request, urlopen

base = "http://127.0.0.1:8001"
with urlopen(Request(base + "/reload", method="POST"), timeout=120) as response:
    loaded = json.load(response)
with urlopen(base + "/health", timeout=15) as response:
    health = json.load(response)
if not loaded["success"] or not health["ready"] or health["snapshot"] != sys.argv[1] or not health["redis_connected"]:
    raise RuntimeError("DeepRAG did not load the restored snapshot and Redis cache")
""", state["snapshot"])
    print(f">>> DeepRAG snapshot {state['snapshot']} is ready ({state['chunks']} chunks, Chapter 91 pending).")


def sync_frontend_assets(site):
    print(">>> Rebuilding logistics_wizard assets and syncing frontend manifest...", flush=True)
    backend("bench", "build", "--app", "logistics_wizard")
    backend("bench", "--site", site, "clear-cache")
    frontend_id = container_id("frontend")
    if not frontend_id:
        return
    backend_id = container_id("backend")
    with TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        for manifest in ("assets.json", "assets-rtl.json"):
            local_file = tmp_path / manifest
            copy(f"{backend_id}:{BENCH}/assets/{manifest}", str(local_file))
            copy(str(local_file), f"{frontend_id}:{BENCH}/assets/{manifest}")
    compose(
        "exec", "-T", "frontend", "bash", "-lc",
        f"if [ -d {BENCH}/apps/logistics_wizard/logistics_wizard/public ]; then "
        f"rm -rf {BENCH}/assets/logistics_wizard && "
        f"ln -s {BENCH}/apps/logistics_wizard/logistics_wizard/public {BENCH}/assets/logistics_wizard; fi",
    )


def main():
    parser = argparse.ArgumentParser(description="Restore the ERP demo snapshot, optionally including DeepRAG.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--from-snapshot", action="store_true")
    modes.add_argument("--seed-only", action="store_true")
    modes.add_argument("--export", action="store_true")
    modes.add_argument("--rag-only", action="store_true")
    parser.add_argument("--rag-dump", default=DUMP_NAME)
    parser.add_argument("--with-rag", action="store_true", help="Also reset DeepRAG before the Chapter 91 upload.")
    parser.add_argument("--site", default=os.environ.get("SITE_NAME", "logistics.local"))
    parser.add_argument("--db-root-password", default=os.environ.get("DB_ROOT_PASSWORD", "admin"))
    options = parser.parse_args()
    snapshot = ROOT / "backups" / "latest"
    if options.export and options.with_rag:
        parser.error("--export cannot be combined with --with-rag")
    if not (options.seed_only or options.export or options.rag_only):
        for name in SNAPSHOT_FILES:
            require_file(snapshot / name)
    if options.with_rag or options.rag_only:
        check_rag_dump(options.rag_dump)
    if options.rag_only:
        reset_rag(options.rag_dump)
        return
    if not container_id("backend"):
        compose("up", "-d", "--wait", "backend", "frontend", "queue-short", "queue-long", "scheduler")

    site = options.site
    if options.seed_only:
        backend("bench", "--site", site, "migrate")
        for filename in ERP_SEED_SCRIPTS:
            container_script(filename, site)
        backend("bench", "--site", site, "clear-cache")
        container_script("reset_demo_site.py", site, site)
        sync_frontend_assets(site)
    else:
        cid = container_id("backend")
        stage = backend("mktemp", "-d", capture_output=True, text=True).stdout.strip()
        try:
            if options.export:
                backend("bench", "--site", site, "backup", "--with-files", "--ignore-backup-conf",
                        "--backup-path-db", f"{stage}/database.sql.gz", "--backup-path-files", f"{stage}/files.tar",
                        "--backup-path-private-files", f"{stage}/private-files.tar", "--backup-path-conf", f"{stage}/site.json")
                snapshot.mkdir(parents=True, exist_ok=True)
                with TemporaryDirectory(dir=snapshot) as temporary:
                    for name in SNAPSHOT_FILES:
                        copy(f"{cid}:{stage}/{name}", str(Path(temporary) / name))
                    for name in SNAPSHOT_FILES:
                        (Path(temporary) / name).replace(snapshot / name)
                (snapshot / "backup_info.txt").write_text(
                    f"site={site}\nupdated_at={datetime.now(timezone.utc).isoformat()}\n", encoding="utf-8",
                )
                print(f">>> Exported ERP demo snapshot to {snapshot}")
                return
            for name in (*SNAPSHOT_FILES, *ERP_SEED_SCRIPTS, "reset_demo_site.py"):
                source = snapshot if name in SNAPSHOT_FILES else SCRIPTS
                copy(str(source / name), f"{cid}:{stage}/{name}")
            backend(PYTHON, f"{stage}/reset_demo_site.py", site, "--snapshot", stage,
                    "--db-root-password", options.db_root_password)
        finally:
            backend("rm", "-rf", stage)
        sync_frontend_assets(site)
    if options.with_rag:
        reset_rag(options.rag_dump)
    print(">>> Demo data is ready.")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"Demo data operation failed with exit status {exc.returncode}. See the output above.") from None
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Demo data operation failed: {exc}") from None
