#!/usr/bin/env python3
"""Audit, cleanup, and backfill the 921 legacy orphan nodes in active snapshot + Apache AGE.

Group 1 (554 nodes): Legacy TT31 context orphans (`tt31:SXVI-C-*`, `tt31:CTX:*`)
  superseded by `tt31:PDF_CTX:*`. Safe to remove from graph_nodes/chunks/embeddings/AGE.
Group 2 (367 nodes): Active legal provisions (`nd26_cp:p*`, `tt02_btttt:p*`, `vbhn05_bgtvt:p*`)
  with active embeddings. NEVER delete! Preserve 100% of chunks/embeddings and connect them
  to LegalDocument -> LegalArticle -> LegalClause (`CONTAINS`) + HS `REFERENCES_CODE` edges.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from psycopg.types.json import Jsonb

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from rag.graph.age_adapter import escape_cypher  # noqa: E402
from rag.utils.files import digest  # noqa: E402
from rag.vectordb.postgres import connect  # noqa: E402

LEGAL_DOC_TITLES = {
    "nd26_cp": "Nghị định 26/2023/NĐ-CP",
    "tt02_btttt": "Thông tư 02/2024/TT-BTTTT",
    "vbhn05_bgtvt": "Văn bản hợp nhất 05/VBHN-BGTVT",
}

_HS8_RE = re.compile(r"\b(\d{4}\.\d{2}\.\d{2})\b")
_HS6_RE = re.compile(r"\b(\d{4}\.\d{2})\b")
_HS4_RE = re.compile(r"(?:nhóm|mã)\s+(?:hàng\s+)?(\d{2}\.\d{2})\b", re.IGNORECASE)


def _cypher_str(val: Any) -> str:
    return escape_cypher(val).replace("$$", "$ $")


def _extract_hs_refs(text: str) -> list[str]:
    refs: list[str] = []
    seen: set[str] = set()
    for pat in (_HS8_RE, _HS6_RE, _HS4_RE):
        for m in pat.finditer(text or ""):
            code = m.group(1).replace(".", "")
            if code not in seen:
                seen.add(code)
                refs.append(code)
    return refs


def collect_plan(conn) -> dict[str, Any]:
    active = conn.execute("SELECT snapshot, profile FROM rag.active WHERE singleton = true").fetchone()
    if not active:
        raise RuntimeError("No active snapshot in rag.active")
    snap = active["snapshot"]
    profile = active["profile"]

    legacy_rows = conn.execute(
        """
        SELECT n.id
        FROM rag.graph_nodes n
        WHERE n.snapshot = %s
          AND (n.id LIKE 'tt31:SXVI-C-%%' OR n.id LIKE 'tt31:CTX:%%')
          AND COALESCE(n.metadata->>'role', '') = 'context'
          AND NOT EXISTS (
              SELECT 1 FROM rag.graph_edges e
              WHERE e.snapshot = %s AND (e.source = n.id OR e.target = n.id)
          )
        ORDER BY n.id
        """,
        (snap, snap),
    ).fetchall()
    legacy_ids = [r["id"] for r in legacy_rows]

    legal_rows = conn.execute(
        """
        SELECT n.id, c.dataset, c.source_text, COALESCE(c.metadata, n.metadata) AS md
        FROM rag.graph_nodes n
        JOIN rag.chunks c ON c.snapshot = n.snapshot AND c.id = n.id
        WHERE n.snapshot = %s
          AND c.dataset = ANY(%s)
          AND NOT EXISTS (
              SELECT 1 FROM rag.graph_edges e
              WHERE e.snapshot = %s AND (e.source = n.id OR e.target = n.id)
          )
        ORDER BY c.dataset, n.id
        """,
        (snap, list(LEGAL_DOC_TITLES.keys()), snap),
    ).fetchall()

    # Build HS code lookup from live active non-virtual graph_nodes
    hs_lookup: dict[str, str] = {}
    hs_rows = conn.execute(
        """
        SELECT id,
               COALESCE(
                   NULLIF(metadata->>'code', ''),
                   NULLIF(metadata->>'code_compact', ''),
                   NULLIF(metadata->>'hs.code_compact', '')
               ) AS code,
               COALESCE((metadata->>'virtual')::boolean, false) AS is_virtual
        FROM rag.graph_nodes
        WHERE snapshot = %s
          AND NOT (id LIKE 'tt31:SXVI-C-%%' OR id LIKE 'tt31:CTX:%%')
        ORDER BY COALESCE((metadata->>'virtual')::boolean, false) ASC, id ASC
        """,
        (snap,),
    ).fetchall()
    for hr in hs_rows:
        code = str(hr["code"] or "").replace(".", "").strip()
        if code and code.isdigit() and len(code) in (4, 6, 8):
            hs_lookup.setdefault(code, hr["id"])

    struct_nodes: dict[str, dict[str, Any]] = {}
    new_edges: list[dict[str, Any]] = []
    legal_clause_ids: list[str] = []
    refs_count = 0

    for row in legal_rows:
        cid = row["id"]
        dataset = row["dataset"]
        md = dict(row["md"] or {})
        legal_clause_ids.append(cid)

        doc_root_id = f"{dataset}:DOC_ROOT"
        if doc_root_id not in struct_nodes:
            doc_title = LEGAL_DOC_TITLES.get(dataset, dataset)
            struct_nodes[doc_root_id] = {
                "id": doc_root_id,
                "metadata": {
                    "type": "legal_document",
                    "age_label": "LegalDocument",
                    "code": dataset,
                    "document_key": dataset,
                    "label": doc_title,
                    "description": doc_title,
                    "role": "scope",
                },
            }

        article_raw = str(md.get("article") or "").strip()
        article_name = article_raw or "Phần mở đầu / Căn cứ pháp lý"
        art_slug = "PREAMBLE" if not article_raw else digest(article_name)[:12]
        art_id = f"{dataset}:ART:{art_slug}"
        if art_id not in struct_nodes:
            struct_nodes[art_id] = {
                "id": art_id,
                "metadata": {
                    "type": "legal_article",
                    "age_label": "LegalArticle",
                    "code": art_slug,
                    "document_key": dataset,
                    "label": article_name[:80],
                    "description": article_name[:200],
                    "article": article_name,
                    "role": "scope",
                },
            }
            new_edges.append(
                {
                    "id": "BACKFILL_EDGE:" + digest((doc_root_id, "CONTAINS", art_id))[:24],
                    "source": doc_root_id,
                    "relation": "CONTAINS",
                    "target": art_id,
                    "metadata": {"document_key": dataset, "basis": "LEGAL_BACKFILL"},
                }
            )

        new_edges.append(
            {
                "id": "BACKFILL_EDGE:" + digest((art_id, "CONTAINS", cid))[:24],
                "source": art_id,
                "relation": "CONTAINS",
                "target": cid,
                "metadata": {"document_key": dataset, "basis": "LEGAL_BACKFILL"},
            }
        )

        for hs_code in _extract_hs_refs(row["source_text"] or ""):
            tgt = hs_lookup.get(hs_code)
            if tgt:
                refs_count += 1
                new_edges.append(
                    {
                        "id": "BACKFILL_EDGE:" + digest((cid, "REFERENCES_CODE", tgt))[:24],
                        "source": cid,
                        "relation": "REFERENCES_CODE",
                        "target": tgt,
                        "metadata": {
                            "document_key": dataset,
                            "ref_code": hs_code,
                            "basis": "LEGAL_BACKFILL_REGEX",
                        },
                    }
                )

    # Deduplicate edges
    unique_edges: dict[tuple[str, str, str], dict[str, Any]] = {}
    for e in new_edges:
        unique_edges.setdefault((e["source"], e["relation"], e["target"]), e)

    return {
        "snapshot": snap,
        "profile": profile,
        "legacy_ids": legacy_ids,
        "legal_rows": [dict(r) for r in legal_rows],
        "legal_clause_ids": legal_clause_ids,
        "struct_nodes": list(struct_nodes.values()),
        "new_edges": list(unique_edges.values()),
        "refs_count": refs_count,
    }


def apply_plan(conn, plan: dict[str, Any]) -> dict[str, Any]:
    snap = plan["snapshot"]
    legacy_ids = plan["legacy_ids"]
    struct_nodes = plan["struct_nodes"]
    new_edges = plan["new_edges"]
    legal_rows = plan["legal_rows"]

    with conn.transaction():
        # 1. Remove genuinely redundant legacy TT31 context orphans (strict FK order)
        if legacy_ids:
            conn.execute(
                "DELETE FROM rag.sparse_postings WHERE snapshot = %s AND chunk_id = ANY(%s)",
                (snap, legacy_ids),
            )
            conn.execute(
                "DELETE FROM rag.embeddings WHERE snapshot = %s AND chunk_id = ANY(%s)",
                (snap, legacy_ids),
            )
            conn.execute(
                "DELETE FROM rag.graph_nodes WHERE snapshot = %s AND id = ANY(%s)",
                (snap, legacy_ids),
            )
            conn.execute(
                "DELETE FROM rag.chunks WHERE snapshot = %s AND id = ANY(%s)",
                (snap, legacy_ids),
            )

        # 2. Insert LegalDocument & LegalArticle nodes and CONTAINS/REFERENCES_CODE edges
        with conn.cursor() as cur:
            if struct_nodes:
                cur.executemany(
                    "INSERT INTO rag.graph_nodes (snapshot, id, metadata) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                    [(snap, n["id"], Jsonb(n["metadata"])) for n in struct_nodes],
                )
            if new_edges:
                cur.executemany(
                    """
                    INSERT INTO rag.graph_edges (snapshot, id, source, target, relation, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                    """,
                    [
                        (snap, e["id"], e["source"], e["target"], e["relation"], Jsonb(e["metadata"]))
                        for e in new_edges
                    ],
                )

        # 3. Synchronize deletion + backfill into Apache AGE graph
        conn.execute("LOAD 'age';")
        conn.execute("SET search_path = ag_catalog, '$user', public;")

        # Ensure vertex labels exist (Apache AGE requires valid MERGE SET syntax without ON CREATE SET)
        existing_labels = {
            r["name"]
            for r in conn.execute(
                """
                SELECT name FROM ag_catalog.ag_label
                WHERE graph = (SELECT graphid FROM ag_catalog.ag_graph WHERE name = 'customs_tariff_graph')
                """
            ).fetchall()
        }
        for lbl_name in ("LegalDocument", "LegalArticle", "LegalNote"):
            if lbl_name not in existing_labels:
                conn.execute("SELECT ag_catalog.create_vlabel('customs_tariff_graph', %s);", (lbl_name,))

        for lid in legacy_ids:
            esc = _cypher_str(lid)
            conn.execute(
                f"SELECT * FROM cypher('customs_tariff_graph', $$ MATCH (v {{id: '{esc}'}}) DETACH DELETE v $$) as (v agtype);"
            )

        has_root = conn.execute(
            "SELECT * FROM cypher('customs_tariff_graph', $$ MATCH (r:TariffRoot {id: 'ROOT_CUSTOMS_TARIFF'}) RETURN r $$) as (r agtype);"
        ).fetchone()
        if not has_root:
            conn.execute(
                """
                SELECT * FROM cypher('customs_tariff_graph', $$
                    CREATE (r:TariffRoot {id: 'ROOT_CUSTOMS_TARIFF', type: 'root', label: 'Danh mục Biểu thuế Hải quan'})
                    RETURN r
                $$) as (r agtype);
                """
            )

        for n in struct_nodes:
            md = n["metadata"]
            vlabel = md["age_label"]
            nid = _cypher_str(n["id"])
            lbl = _cypher_str(md["label"])
            typ = _cypher_str(md["type"])
            code = _cypher_str(md["code"])
            doc_key = _cypher_str(md["document_key"])
            desc = _cypher_str(md["description"])
            conn.execute(
                f"""
                SELECT * FROM cypher('customs_tariff_graph', $$
                    MERGE (v:{vlabel} {{id: '{nid}'}})
                    SET v.label = '{lbl}', v.type = '{typ}', v.code = '{code}', v.document_key = '{doc_key}', v.description = '{desc}'
                    RETURN v
                $$) as (v agtype);
                """
            )
            if vlabel == "LegalDocument":
                conn.execute(
                    f"""
                    SELECT * FROM cypher('customs_tariff_graph', $$
                        MATCH (r:TariffRoot {{id: 'ROOT_CUSTOMS_TARIFF'}}), (d:LegalDocument {{id: '{nid}'}})
                        MERGE (r)-[rel:CONTAINS]->(d)
                        RETURN rel
                    $$) as (rel agtype);
                    """
                )

        # Update existing LegalNote clause vertices with document_key (or create if missing)
        for lr in legal_rows:
            cid = _cypher_str(lr["id"])
            doc_key = _cypher_str(lr["dataset"])
            desc = _cypher_str(str(lr["source_text"] or "")[:200])
            conn.execute(
                f"""
                SELECT * FROM cypher('customs_tariff_graph', $$
                    MERGE (c:LegalNote {{id: '{cid}'}})
                    SET c.document_key = '{doc_key}',
                        c.type = 'legal_clause',
                        c.description = '{desc}'
                    RETURN c
                $$) as (c agtype);
                """
            )

        for e in new_edges:
            src = _cypher_str(e["source"])
            tgt = _cypher_str(e["target"])
            rel = e["relation"]
            eid = _cypher_str(e["id"])
            doc_key = _cypher_str(e["metadata"].get("document_key") or "")
            conn.execute(
                f"""
                SELECT * FROM cypher('customs_tariff_graph', $$
                    MATCH (a {{id: '{src}'}}), (b {{id: '{tgt}'}})
                    MERGE (a)-[r:{rel}]->(b)
                    SET r.id = '{eid}', r.document_key = '{doc_key}'
                    RETURN r
                $$) as (r agtype);
                """
            )

    # Post-check counts
    orphan_sql = conn.execute(
        """
        SELECT COUNT(*) AS cnt
        FROM rag.graph_nodes n
        WHERE n.snapshot = %s
          AND NOT EXISTS (
              SELECT 1 FROM rag.graph_edges e
              WHERE e.snapshot = %s AND (e.source = n.id OR e.target = n.id)
          )
        """,
        (snap, snap),
    ).fetchone()["cnt"]

    legal_chunk_counts = conn.execute(
        """
        SELECT dataset, COUNT(*) AS cnt
        FROM rag.chunks
        WHERE snapshot = %s AND dataset = ANY(%s)
        GROUP BY dataset
        ORDER BY dataset
        """,
        (snap, list(LEGAL_DOC_TITLES.keys())),
    ).fetchall()

    return {
        "deleted_legacy_tt31_contexts": len(legacy_ids),
        "created_legal_struct_nodes": len(struct_nodes),
        "created_legal_edges": len(new_edges),
        "remaining_orphan_nodes_sql": orphan_sql,
        "preserved_legal_chunk_counts": {r["dataset"]: r["cnt"] for r in legal_chunk_counts},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply cleanup & backfill (default is dry-run)")
    args = parser.parse_args()

    with connect() as conn:
        plan = collect_plan(conn)
        summary = {
            "mode": "apply" if args.apply else "dry_run",
            "snapshot": plan["snapshot"],
            "legacy_tt31_context_orphans_to_delete": len(plan["legacy_ids"]),
            "legal_clause_orphans_to_backfill": len(plan["legal_clause_ids"]),
            "legal_by_dataset": {
                ds: sum(1 for r in plan["legal_rows"] if r["dataset"] == ds)
                for ds in sorted(LEGAL_DOC_TITLES.keys())
            },
            "new_struct_nodes_to_add": len(plan["struct_nodes"]),
            "new_edges_to_add": len(plan["new_edges"]),
            "hs_reference_edges": plan["refs_count"],
        }
        if args.apply:
            summary["applied"] = apply_plan(conn, plan)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
