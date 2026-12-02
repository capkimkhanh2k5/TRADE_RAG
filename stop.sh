#!/usr/bin/env bash
set -euo pipefail

# Dừng toàn bộ Docker stack (KHÔNG xóa volume để giữ nguyên dữ liệu MariaDB, PostgreSQL RAG, sites).

BENCH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BENCH_DIR"

echo "🛑 Đang dừng toàn bộ dịch vụ Logistics AI Copilot & DeepRAG..."
docker compose down
echo "✅ Đã dừng sạch toàn bộ container (dữ liệu database và sites được giữ nguyên)."
