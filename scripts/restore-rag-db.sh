#!/usr/bin/env bash
set -euo pipefail

# Restore clean RAG schema (pgvector + chunks + embeddings) and Apache AGE graph into Postgres
# Usage: ./scripts/restore-rag-db.sh [hs_rag_18bb51f9.dump]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

DUMP_NAME="${1:-hs_rag_18bb51f9.dump}"
HOST_DUMP_PATH="backups/rag/$DUMP_NAME"

if [[ ! -f "$HOST_DUMP_PATH" ]]; then
  echo "[ERROR] Dump file not found at $REPO_ROOT/$HOST_DUMP_PATH" >&2
  echo "        Download it from GitHub Releases / Team Drive first." >&2
  exit 1
fi

echo ">>> [1/5] Ensuring postgres service is up & healthy..."
docker compose up -d postgres >/dev/null
for i in $(seq 1 30); do
  if docker compose exec -T postgres pg_isready -U rag -d hs_rag >/dev/null 2>&1; then
    break
  fi
  sleep 2
done
docker compose exec -T postgres pg_isready -U rag -d hs_rag >/dev/null

echo ">>> [2/5] Installing extensions (vector, unaccent, age) and resetting rag schema..."
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag -c "
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS age CASCADE;
DROP SCHEMA IF EXISTS rag CASCADE;
"

echo ">>> [3/5] Restoring rag schema from /rag-backups/$DUMP_NAME ..."
docker compose exec -T postgres pg_restore -U rag -d hs_rag --no-owner --no-privileges --exit-on-error "/rag-backups/$DUMP_NAME"

echo ">>> [4/5] Rebuilding Apache AGE graph (customs_tariff_graph)..."
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag -c "
LOAD 'age';
SET search_path = ag_catalog, \"\$user\", public;
DO \$\$
BEGIN
    IF EXISTS (SELECT 1 FROM ag_catalog.ag_graph WHERE name = 'customs_tariff_graph') THEN
        PERFORM ag_catalog.drop_graph('customs_tariff_graph', true);
    END IF;
END \$\$;
"
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag -f /rag-sql/002_apache_age_schema.sql >/dev/null
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U rag -d hs_rag -f /rag-sql/003_customs_graph_age_data.sql >/dev/null

echo ">>> [5/5] Verifying restored row counts & reloading ai-rag-service..."
docker compose exec -T postgres psql -U rag -d hs_rag -c "
SELECT snapshot, count(*) AS chunks FROM rag.chunks GROUP BY snapshot;
SELECT count(*) AS embeddings FROM rag.embeddings;
SELECT * FROM rag.active;
LOAD 'age';
SET search_path = ag_catalog, \"\$user\", public;
SELECT count(*) AS age_vertices FROM cypher('customs_tariff_graph', \$\$ MATCH (n) RETURN n \$\$) AS (v agtype);
"

if curl --noproxy '*' -sf -X POST http://127.0.0.1:8001/reload >/dev/null 2>&1; then
  echo "  Hot-reloaded running ai-rag-service."
  curl --noproxy '*' -s http://127.0.0.1:8001/health && echo ""
else
  echo "  ai-rag-service is not listening yet (will load restored snapshot when started)."
fi

echo ">>> Restore completed successfully!"
