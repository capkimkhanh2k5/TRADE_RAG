"""Ingestion Orchestrator and Background Job Processor.
Handles transactional outbox, BGE-M3 embedding, pgvector writing, Apache AGE sync, and atomic publication.
"""

import datetime
import json
import logging
import re
import uuid
from typing import Any, Optional

import numpy as np
import psycopg
from psycopg.types.json import Jsonb

from config.retrieval import retrieval_config
from config.settings import ROOT
from rag.embedding.bge_m3 import Embedder
from rag.embedding.validation import validate_vectors
from rag.graph.age_adapter import escape_cypher
from rag.ingestion.jobs.hs_graph_builder import HierarchyValidationError, HSGraphBuilder
from rag.utils.canonical_id import normalize_document_key
from rag.utils.files import digest
from rag.vectordb.postgres import connect, counts, ingest

logger = logging.getLogger("rag.ingestion.orchestrator")


def _clean_row(row: dict) -> dict:
    cleaned = {}
    for k, v in row.items():
        if isinstance(v, (datetime.date, datetime.datetime, uuid.UUID)):
            cleaned[k] = str(v)
        elif isinstance(v, dict):
            cleaned[k] = _clean_row(v)
        elif isinstance(v, list):
            cleaned[k] = [str(x) if isinstance(x, (datetime.date, datetime.datetime, uuid.UUID)) else x for x in v]
        else:
            cleaned[k] = v
    return cleaned


class IngestionOrchestrator:
    """Coordinates the end-to-end ingestion of approved staging snapshots into Official Knowledge Base."""

    @classmethod
    def queue_ingestion_job(
        cls,
        staged_document_id: str,
        snapshot_id: str,
        idempotency_key: Optional[str] = None,
    ) -> str:
        key = idempotency_key or f"job-{snapshot_id}"
        with connect() as conn, conn.transaction():
            # Check idempotency
            existing = conn.execute(
                "SELECT id, status FROM rag.ingestion_jobs WHERE idempotency_key = %s",
                (key,),
            ).fetchone()
            if existing:
                return str(existing["id"])

            snap = conn.execute(
                "SELECT total_records FROM rag.approved_snapshots WHERE id = %s",
                (snapshot_id,),
            ).fetchone()
            if not snap:
                raise ValueError(f"Approved snapshot not found: {snapshot_id}")

            job_id = str(uuid.uuid4())
            conn.execute(
                """
                INSERT INTO rag.ingestion_jobs (
                    id, staged_document_id, snapshot_id, idempotency_key,
                    status, stage, total_chunks, processed_chunks
                ) VALUES (%s, %s, %s, %s, 'QUEUED', 'INIT', %s, 0)
                """,
                (job_id, staged_document_id, snapshot_id, key, snap["total_records"]),
            )

            # Insert into transactional outbox
            conn.execute(
                """
                INSERT INTO rag.ingestion_outbox (
                    job_id, event_type, payload, status
                ) VALUES (%s, 'INGESTION_QUEUED', %s, 'PENDING')
                """,
                (
                    job_id,
                    Jsonb(
                        {
                            "job_id": job_id,
                            "staged_document_id": staged_document_id,
                            "snapshot_id": snapshot_id,
                        }
                    ),
                ),
            )
            return job_id

    @classmethod
    def execute_job(
        cls,
        job_id: str,
        activate_snapshot: bool = True,
        embedder: Optional[Embedder] = None,
    ) -> dict[str, Any]:
        """Executes an ingestion job from approved snapshot to published Knowledge Base."""
        with connect() as conn:
            job = conn.execute(
                "SELECT * FROM rag.ingestion_jobs WHERE id = %s", (job_id,)
            ).fetchone()
            if not job:
                raise ValueError(f"Ingestion job not found: {job_id}")
            if job["status"] == "COMPLETED":
                return {"job_id": job_id, "status": "COMPLETED", "message": "Already completed"}

            # Mark running
            conn.execute(
                "UPDATE rag.ingestion_jobs SET status = 'RUNNING', started_at = clock_timestamp(), stage = 'EMBEDDING' WHERE id = %s",
                (job_id,),
            )

        try:
            # 1. Fetch approved snapshot
            with connect() as conn:
                snap = conn.execute(
                    "SELECT * FROM rag.approved_snapshots WHERE id = %s",
                    (job["snapshot_id"],),
                ).fetchone()
                if not snap:
                    raise ValueError(f"Snapshot not found: {job['snapshot_id']}")

                staged_doc_row = conn.execute(
                    "SELECT * FROM rag.staged_documents WHERE id = %s",
                    (job["staged_document_id"],),
                ).fetchone()

                raw_snap_data = snap["snapshot_data"]
                if isinstance(raw_snap_data, dict):
                    staged_records = list(raw_snap_data.get("chunks") or [])
                    staged_nodes = list(raw_snap_data.get("nodes") or [])
                    doc_meta = dict(raw_snap_data.get("document") or {})
                else:
                    staged_records = list(raw_snap_data or [])
                    staged_nodes = []
                    doc_meta = {}

                if staged_doc_row:
                    sd = dict(staged_doc_row)
                    doc_meta.setdefault("id", str(sd["id"]))
                    doc_meta.setdefault("filename", sd.get("filename"))
                    doc_meta.setdefault("file_sha256", str(sd.get("file_sha256") or "").strip())
                    doc_meta.setdefault("document_type", sd.get("document_type"))
                    doc_meta.setdefault("document_no", sd.get("document_no"))
                    doc_meta.setdefault("title", (sd.get("metadata") or {}).get("title"))

                # Backward-compatible recovery of staged_nodes for v1 snapshots
                if not staged_nodes:
                    db_nodes = conn.execute(
                        "SELECT * FROM rag.staged_nodes WHERE document_id = %s ORDER BY node_order ASC",
                        (job["staged_document_id"],),
                    ).fetchall()
                    staged_nodes = [_clean_row(dict(n)) for n in db_nodes]

                # 2. Fetch current active snapshot to build cumulative records
                active = conn.execute("SELECT snapshot, profile FROM rag.active").fetchone()
                active_snapshot_id = active["snapshot"] if active else None
                active_profile_id = active["profile"] if active else None

                existing_chunks: list[dict] = []
                existing_nodes: list[dict] = []
                existing_edges: list[dict] = []

                if active_snapshot_id:
                    existing_chunks = [
                        _clean_row(dict(r))
                        for r in conn.execute(
                            "SELECT * FROM rag.chunks WHERE snapshot = %s",
                            (active_snapshot_id,),
                        ).fetchall()
                    ]
                    existing_nodes = [
                        _clean_row(dict(r))
                        for r in conn.execute(
                            "SELECT * FROM rag.graph_nodes WHERE snapshot = %s",
                            (active_snapshot_id,),
                        ).fetchall()
                    ]
                    existing_edges = [
                        _clean_row(dict(r))
                        for r in conn.execute(
                            "SELECT * FROM rag.graph_edges WHERE snapshot = %s",
                            (active_snapshot_id,),
                        ).fetchall()
                    ]

            # 3. Format staged chunks & AST nodes into official canonical records + Graph
            built = HSGraphBuilder.build_records_and_graph(
                staged_chunks=staged_records,
                staged_nodes=staged_nodes,
                document_meta=doc_meta,
                existing_nodes_for_refs=existing_nodes,
            )
            new_records: list[dict] = built["records"]
            new_nodes: list[dict] = built["nodes"]
            new_edges: list[dict] = built["edges"]
            is_hs_doc: bool = bool(built["is_hs"])

            # Idempotency / Document & Chapter Scope Replacement:
            staged_doc_id = str(job["staged_document_id"])
            target_datasets = {r["dataset"] for r in new_records if r.get("dataset")}
            new_record_ids = {r["id"] for r in new_records}
            new_node_ids = {n["id"] for n in new_nodes}
            target_chapters = {r["chapter"] for r in new_records if r.get("chapter")}

            purged_existing_chunks = []
            purged_chunk_ids: set[str] = set()
            target_prefixes = {
                ":".join(r["id"].split(":", 2)[:2]) + ":"
                for r in new_records
                if r.get("id") and r["id"].count(":") >= 2
            }

            for c in existing_chunks:
                c_dataset = c.get("dataset")
                c_id = c.get("id", "")
                c_meta = c.get("metadata") or {}
                c_staged_doc_id = c_meta.get("staged_document_id")

                if is_hs_doc and target_chapters:
                    should_purge = (
                        c_id in new_record_ids
                        or (staged_doc_id and c_staged_doc_id == staged_doc_id)
                        or (c_dataset in target_datasets and c.get("chapter") in target_chapters)
                    )
                else:
                    should_purge = (
                        c_id in new_record_ids
                        or (staged_doc_id and c_staged_doc_id == staged_doc_id)
                        or (c_dataset in target_datasets)
                        or any(c_id.startswith(pfx) for pfx in target_prefixes)
                    )

                if should_purge:
                    purged_chunk_ids.add(c_id)
                else:
                    purged_existing_chunks.append(c)

            combined_by_id = {c["id"]: c for c in purged_existing_chunks}
            for rec in new_records:
                combined_by_id[rec["id"]] = rec
            combined_chunks = list(combined_by_id.values())

            # Ensure all chunks have input_hash and lexical_text populated
            for c in combined_chunks:
                if "input_hash" not in c:
                    c["input_hash"] = digest(c["embedding_text"])
                if "lexical_text" not in c:
                    c["lexical_text"] = c.get("embedding_text") or c.get("source_text") or ""

            # Combined graph nodes with scoped replacement
            purged_existing_nodes = []
            for n in existing_nodes:
                n_id = n.get("id", "")
                n_md = n.get("metadata") or {}
                n_doc_key = n_md.get("document_key")
                n_chap = n_md.get("chapter")
                n_type = n_md.get("type")
                n_staged_doc_id = n_md.get("staged_document_id")

                if is_hs_doc and target_chapters:
                    should_purge_node = (
                        n_id in new_node_ids
                        or n_id in purged_chunk_ids
                        or (staged_doc_id and n_staged_doc_id == staged_doc_id)
                        or (
                            n_doc_key in target_datasets
                            and n_chap in target_chapters
                            and n_type != "section"
                        )
                    )
                else:
                    should_purge_node = (
                        n_id in new_node_ids
                        or n_id in purged_chunk_ids
                        or (staged_doc_id and n_staged_doc_id == staged_doc_id)
                        or (n_doc_key in target_datasets)
                        or any(n_id.startswith(pfx) for pfx in target_prefixes)
                    )

                if not should_purge_node:
                    purged_existing_nodes.append(n)

            purged_node_ids = {n["id"] for n in existing_nodes} - {
                n["id"] for n in purged_existing_nodes
            }

            nodes_by_id = {n["id"]: n for n in purged_existing_nodes}
            for n in new_nodes:
                nodes_by_id[n["id"]] = n
            combined_nodes = list(nodes_by_id.values())

            # Combined graph edges with idempotent edge purge & dedup
            valid_node_ids = set(nodes_by_id.keys())
            new_edge_keys = {(e["source"], e["relation"], e["target"]) for e in new_edges}
            edge_map: dict[tuple[str, str, str], dict] = {}
            for e in existing_edges:
                src, rel, tgt = e.get("source"), e.get("relation"), e.get("target")
                if not src or not tgt or not rel:
                    continue
                if src in purged_node_ids or tgt in purged_node_ids:
                    continue
                if src not in valid_node_ids or tgt not in valid_node_ids:
                    continue
                key = (src, rel, tgt)
                if key not in new_edge_keys and key not in edge_map:
                    edge_map[key] = e

            for e in new_edges:
                src, rel, tgt = e["source"], e["relation"], e["target"]
                if src in valid_node_ids and tgt in valid_node_ids and src != tgt:
                    edge_map[(src, rel, tgt)] = e

            combined_edges = list(edge_map.values())

            # Hard Verification Gate (Fail-Fast BEFORE Embedding & Publication)
            hierarchy_report: Optional[dict[str, Any]] = None
            if is_hs_doc:
                hierarchy_report = HSGraphBuilder.verify_hs_hierarchy(
                    staged_chunks=new_records,
                    staged_nodes=staged_nodes,
                    document_meta=doc_meta,
                    combined_records=combined_chunks,
                    combined_nodes=combined_nodes,
                    combined_edges=combined_edges,
                )
                if not hierarchy_report["valid"]:
                    with connect() as conn, conn.transaction():
                        conn.execute(
                            """
                            UPDATE rag.ingestion_jobs
                            SET status = 'FAILED',
                                stage = 'HIERARCHY_VERIFY',
                                error_code = 'HS_HIERARCHY_INVALID',
                                error_message = %s,
                                finished_at = clock_timestamp()
                            WHERE id = %s
                            """,
                            (json.dumps(hierarchy_report, ensure_ascii=False), job_id),
                        )
                        conn.execute(
                            """
                            UPDATE rag.staged_documents
                            SET status = 'IN_REVIEW',
                                metadata = COALESCE(metadata, '{}'::jsonb) || jsonb_build_object('hierarchy_validation', %s::jsonb)
                            WHERE id = %s
                            """,
                            (Jsonb(hierarchy_report), job["staged_document_id"]),
                        )
                    failed_codes = [item["code"] for item in hierarchy_report["invalid_items"][:10]]
                    raise HierarchyValidationError(
                        f"Publish blocked: HS hierarchy verification failed for {hierarchy_report['invalid_hs8']} entries ({', '.join(failed_codes)}).",
                        hierarchy_report,
                    )

            # Compute new snapshot ID
            snapshot_manifest = {
                "records_hash": digest(combined_chunks),
                "nodes_hash": digest(combined_nodes),
                "edges_hash": digest(combined_edges),
                "staged_snapshot_id": str(snap["id"]),
                "parent_snapshot": str(active_snapshot_id) if active_snapshot_id else None,
            }
            new_snapshot_id = digest(snapshot_manifest)[:24]

            # 4. Generate Embeddings using BGE-M3 (Cache-First Pipeline)
            embedder = embedder or Embedder()
            profile_id = embedder.profile_id

            cached_vectors: dict[str, np.ndarray] = {}
            cached_sparse: dict[str, dict] = {}

            # Step 4a: Fast lookup in active snapshot
            if active_snapshot_id and active_profile_id == profile_id:
                with connect() as conn:
                    rows = conn.execute(
                        "SELECT chunk_id, embedding FROM rag.embeddings WHERE snapshot = %s AND profile = %s",
                        (active_snapshot_id, active_profile_id),
                    ).fetchall()
                    for r in rows:
                        cached_vectors[r["chunk_id"]] = np.array(r["embedding"], dtype=np.float32)

                    if embedder.cfg["sparse"]:
                        s_rows = conn.execute(
                            "SELECT chunk_id, token, weight FROM rag.sparse_postings WHERE snapshot = %s AND profile = %s",
                            (active_snapshot_id, active_profile_id),
                        ).fetchall()
                        for sr in s_rows:
                            cached_sparse.setdefault(sr["chunk_id"], {})[str(sr["token"])] = float(
                                sr["weight"]
                            )

            # Step 4b: Check Global Content-Hash Embedding Cache for any unresolved chunks
            unresolved_chunks = [c for c in combined_chunks if c["id"] not in cached_vectors]
            if unresolved_chunks:
                hash_to_chunks: dict[str, list[dict]] = {}
                for c in unresolved_chunks:
                    chash = c.get("input_hash") or digest(c["embedding_text"])
                    hash_to_chunks.setdefault(chash, []).append(c)

                query_hashes = list(hash_to_chunks.keys())
                with connect() as conn:
                    batch_size = 500
                    for i in range(0, len(query_hashes), batch_size):
                        sub_hashes = query_hashes[i : i + batch_size]
                        cache_rows = conn.execute(
                            """
                            SELECT content_hash, dense_vector, sparse_weights
                            FROM rag.embedding_cache
                            WHERE profile_id = %s AND content_hash = ANY(%s)
                            """,
                            (profile_id, sub_hashes),
                        ).fetchall()

                        for cr in cache_rows:
                            h = cr["content_hash"]
                            vec = np.array(cr["dense_vector"], dtype=np.float32)
                            sp = cr["sparse_weights"] or {}
                            for target_c in hash_to_chunks.get(h, []):
                                cached_vectors[target_c["id"]] = vec
                                cached_sparse[target_c["id"]] = sp

                cache_hit_count = len(unresolved_chunks) - len([c for c in combined_chunks if c["id"] not in cached_vectors])
                if cache_hit_count > 0:
                    logger.info("Global Embedding Cache: %d hits out of %d unresolved chunks!", cache_hit_count, len(unresolved_chunks))

            # Step 4c: Only encode truly missing chunks
            missing_chunks = [c for c in combined_chunks if c["id"] not in cached_vectors]
            if missing_chunks:
                logger.info(
                    "Encoding %d missing chunks via BGE-M3 Embedder...", len(missing_chunks)
                )
                encoded = embedder.encode([c["embedding_text"] for c in missing_chunks])
                new_cache_rows = []
                for c, v, w in zip(missing_chunks, encoded["dense"], encoded["sparse"], strict=True):
                    cached_vectors[c["id"]] = v
                    cached_sparse[c["id"]] = w
                    chash = c.get("input_hash") or digest(c["embedding_text"])
                    new_cache_rows.append((chash, profile_id, v.tolist(), json.dumps(w)))

                # Persist newly computed vectors to global embedding cache
                if new_cache_rows:
                    with connect() as conn:
                        with conn.cursor() as cur:
                            cur.executemany(
                                """
                                INSERT INTO rag.embedding_cache (content_hash, profile_id, dense_vector, sparse_weights)
                                VALUES (%s, %s, %s, %s::jsonb)
                                ON CONFLICT (content_hash, profile_id) DO NOTHING
                                """,
                                new_cache_rows,
                            )
                            conn.commit()

            # Build ordered vectors array matching combined_chunks
            combined_dense = np.stack([cached_vectors[c["id"]] for c in combined_chunks])
            combined_sparse = [cached_sparse.get(c["id"], {}) for c in combined_chunks]

            bundle = {
                "snapshot": new_snapshot_id,
                "manifest": snapshot_manifest,
                "records": combined_chunks,
                "nodes": combined_nodes,
                "edges": combined_edges,
            }

            manifest_meta = {
                "snapshot": new_snapshot_id,
                "profile_id": profile_id,
                "profile": embedder.profile,
                "ids": [c["id"] for c in combined_chunks],
                "input_hashes": [c.get("input_hash") or digest(c["embedding_text"]) for c in combined_chunks],
            }

            # 5. Ingest into PostgreSQL
            with connect() as conn:
                conn.execute(
                    "UPDATE rag.ingestion_jobs SET stage = 'VECTOR_WRITE' WHERE id = %s",
                    (job_id,),
                )
                ingest_res = ingest(
                    conn=conn,
                    bundle=bundle,
                    manifest=manifest_meta,
                    dense=combined_dense,
                    sparse=combined_sparse,
                    apply=True,
                )

            # 6. Synchronize into Apache AGE Graph
            with connect() as conn:
                conn.execute(
                    "UPDATE rag.ingestion_jobs SET stage = 'GRAPH_SYNC' WHERE id = %s",
                    (job_id,),
                )
                age_sync_stats = cls._sync_age_graph(
                    conn,
                    new_nodes,
                    new_edges,
                    purged_node_ids=purged_node_ids,
                )

            # 7. Verification stage
            with connect() as conn:
                conn.execute(
                    "UPDATE rag.ingestion_jobs SET stage = 'VERIFYING' WHERE id = %s",
                    (job_id,),
                )
                verified_counts = counts(conn, new_snapshot_id, profile_id)
                if verified_counts["chunks"] != len(combined_chunks):
                    raise ValueError(
                        f"Integrity check failed: expected {len(combined_chunks)} chunks, found {verified_counts['chunks']}"
                    )

            # 8. Publication: Atomic switch of active pointer & retrieval policies
            with connect() as conn, conn.transaction():
                if activate_snapshot:
                    conn.execute(
                        """
                        INSERT INTO rag.active (singleton, snapshot, profile)
                        VALUES (true, %s, %s)
                        ON CONFLICT (singleton) DO UPDATE
                        SET snapshot = EXCLUDED.snapshot, profile = EXCLUDED.profile
                        """,
                        (new_snapshot_id, profile_id),
                    )

                    # Update retrieval policies so Retriever stays synchronized
                    for p_name in ["config/selected_retrieval.json", "config/unified_retrieval.json"]:
                        policy_path = ROOT / p_name
                        if policy_path.exists():
                            try:
                                pol = json.loads(policy_path.read_text())
                                pol["snapshot"] = new_snapshot_id
                                pol["profile"] = profile_id
                                policy_path.write_text(json.dumps(pol, ensure_ascii=False, indent=2) + "\n")
                            except Exception as pe:
                                logger.warning("Could not update policy file %s: %s", p_name, pe)

                # Mark job as COMPLETED
                conn.execute(
                    """
                    UPDATE rag.ingestion_jobs
                    SET status = 'COMPLETED', stage = 'PUBLISHED', processed_chunks = %s, finished_at = clock_timestamp()
                    WHERE id = %s
                    """,
                    (len(combined_chunks), job_id),
                )

                # Mark staged document as COMMITTED
                conn.execute(
                    """
                    UPDATE rag.staged_documents
                    SET status = 'COMMITTED', committed_at = clock_timestamp()
                    WHERE id = %s
                    """,
                    (job["staged_document_id"],),
                )

                # Mark outbox event as DISPATCHED
                conn.execute(
                    """
                    UPDATE rag.ingestion_outbox
                    SET status = 'DISPATCHED', dispatched_at = clock_timestamp()
                    WHERE job_id = %s
                    """,
                    (job_id,),
                )

            logger.info(
                "Ingestion Job %s completed successfully. Published snapshot: %s | new_nodes=%d | new_edges=%d | age=%s",
                job_id,
                new_snapshot_id,
                len(new_nodes),
                len(new_edges),
                age_sync_stats,
            )
            return {
                "job_id": job_id,
                "status": "COMPLETED",
                "new_snapshot_id": new_snapshot_id,
                "total_active_chunks": len(combined_chunks),
                "counts": verified_counts,
                "graph_stats": {
                    "new_nodes": len(new_nodes),
                    "new_edges": len(new_edges),
                    "purged_nodes": len(purged_node_ids),
                    **age_sync_stats,
                },
                "hierarchy_verification": hierarchy_report,
            }

        except HierarchyValidationError:
            logger.warning("Ingestion Job %s blocked by HS Hierarchy Verification Gate", job_id)
            raise
        except Exception as exc:
            logger.exception("Ingestion Job %s failed: %s", job_id, exc)
            with connect() as conn:
                conn.execute(
                    """
                    UPDATE rag.ingestion_jobs
                    SET status = 'FAILED', error_code = 'INGESTION_ERROR', error_message = %s, finished_at = clock_timestamp()
                    WHERE id = %s
                    """,
                    (str(exc), job_id),
                )
            raise

    @staticmethod
    def _cypher_str(value: Any) -> str:
        return escape_cypher(value).replace("$$", "$ $")

    @classmethod
    def _sync_age_graph(
        cls,
        conn: psycopg.Connection,
        new_nodes: list[dict],
        new_edges: list[dict],
        *,
        purged_node_ids: set[str] | None = None,
    ) -> dict[str, int]:
        """Synchronize vertices (typed labels) and typed edges into Apache AGE graph."""
        if not new_nodes and not new_edges and not purged_node_ids:
            return {"age_nodes_synced": 0, "age_edges_synced": 0, "age_nodes_purged": 0}

        allowed_labels = {
            "Section",
            "Chapter",
            "Heading",
            "Subheading",
            "TariffNode",
            "BranchContext",
            "LegalNote",
            "LegalDocument",
            "LegalArticle",
        }
        new_node_ids = {n["id"] for n in new_nodes}
        stale_delete_ids = sorted((purged_node_ids or set()) - new_node_ids)

        nodes_synced = 0
        edges_synced = 0
        nodes_purged = 0

        with conn.transaction():
            conn.execute("LOAD 'age';")
            conn.execute("SET search_path = ag_catalog, '$user', public;")

            # 1. Remove genuinely deleted stale vertices (preserving edges to unrelated chapters)
            for stale_id in stale_delete_ids:
                sid_esc = cls._cypher_str(stale_id)
                with conn.transaction():
                    conn.execute(
                        f"SELECT * FROM cypher('customs_tariff_graph', $$ MATCH (v {{id: '{sid_esc}'}}) DETACH DELETE v $$) as (v agtype);"
                    )
                    nodes_purged += 1

            # 1b. Ensure required vertex labels exist
            existing_labels = {
                r["name"]
                for r in conn.execute(
                    """
                    SELECT name FROM ag_catalog.ag_label
                    WHERE graph = (SELECT graphid FROM ag_catalog.ag_graph WHERE name = 'customs_tariff_graph')
                    """
                ).fetchall()
            }
            for n in new_nodes:
                raw_lbl = str((n.get("metadata") or {}).get("age_label") or "TariffNode")
                vlabel = raw_lbl if raw_lbl in allowed_labels else "TariffNode"
                if vlabel not in existing_labels:
                    conn.execute("SELECT ag_catalog.create_vlabel('customs_tariff_graph', %s);", (vlabel,))
                    existing_labels.add(vlabel)

            # 2. Ensure global root exists (avoid ON CREATE SET unsupported by AGE Cypher)
            if "TariffRoot" not in existing_labels:
                conn.execute("SELECT ag_catalog.create_vlabel('customs_tariff_graph', 'TariffRoot');")
                existing_labels.add("TariffRoot")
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

            # 3. Merge vertices with proper AGE label & rich metadata attributes
            top_root_targets: list[str] = []
            for n in new_nodes:
                md = n.get("metadata") or {}
                raw_label = str(md.get("age_label") or "TariffNode")
                vlabel = raw_label if raw_label in allowed_labels else "TariffNode"

                nid = cls._cypher_str(n["id"])
                lbl = cls._cypher_str(md.get("label") or n["id"])
                typ = cls._cypher_str(md.get("type") or "item")
                code = cls._cypher_str(md.get("code") or "")
                chap = cls._cypher_str(md.get("chapter") or "")
                sec = cls._cypher_str(md.get("section") or "")
                doc_key = cls._cypher_str(md.get("document_key") or "")
                desc = cls._cypher_str(str(md.get("description") or "")[:200])
                lvl = md.get("level")
                lvl_clause = f", v.level = {int(lvl)}" if isinstance(lvl, int) else ""

                cypher = f"""
                SELECT * FROM cypher('customs_tariff_graph', $$
                    MERGE (v:{vlabel} {{id: '{nid}'}})
                    SET v.label = '{lbl}',
                        v.type = '{typ}',
                        v.code = '{code}',
                        v.chapter = '{chap}',
                        v.section = '{sec}',
                        v.document_key = '{doc_key}',
                        v.description = '{desc}'{lvl_clause}
                    RETURN v
                $$) as (v agtype);
                """
                conn.execute(cypher)
                nodes_synced += 1
                if vlabel in ("Section", "LegalDocument"):
                    top_root_targets.append(n["id"])

            # 4. Attach top-level Section / LegalDocument vertices to ROOT_CUSTOMS_TARIFF
            if "CONTAINS" not in existing_labels:
                conn.execute("SELECT ag_catalog.create_elabel('customs_tariff_graph', 'CONTAINS');")
                existing_labels.add("CONTAINS")
            for top_id in top_root_targets:
                tid_esc = cls._cypher_str(top_id)
                conn.execute(
                    f"""
                    SELECT * FROM cypher('customs_tariff_graph', $$
                        MATCH (r:TariffRoot {{id: 'ROOT_CUSTOMS_TARIFF'}}), (s {{id: '{tid_esc}'}})
                        MERGE (r)-[e:CONTAINS]->(s)
                        RETURN e
                    $$) as (e agtype);
                    """
                )

            # 5. Merge all typed graph edges
            for e in new_edges:
                src = cls._cypher_str(e["source"])
                tgt = cls._cypher_str(e["target"])
                rel = re.sub(r"[^A-Z0-9_]", "_", str(e.get("relation") or "").upper()).strip("_")
                if not rel or rel[0].isdigit():
                    rel = "RELATED_TO"
                if rel not in existing_labels:
                    conn.execute("SELECT ag_catalog.create_elabel('customs_tariff_graph', %s);", (rel,))
                    existing_labels.add(rel)
                eid = cls._cypher_str(e.get("id") or "")
                doc_key = cls._cypher_str((e.get("metadata") or {}).get("document_key") or "")

                cypher_edge = f"""
                SELECT * FROM cypher('customs_tariff_graph', $$
                    MATCH (a {{id: '{src}'}}), (b {{id: '{tgt}'}})
                    MERGE (a)-[r:{rel}]->(b)
                    SET r.id = '{eid}', r.document_key = '{doc_key}'
                    RETURN r
                $$) as (r agtype);
                """
                conn.execute(cypher_edge)
                edges_synced += 1

        return {
            "age_nodes_synced": nodes_synced,
            "age_edges_synced": edges_synced,
            "age_nodes_purged": nodes_purged,
        }
