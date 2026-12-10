#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/sync_demo_data.py" --rag-only --rag-dump "${1:-hs_rag_18bb51f9.dump}"
