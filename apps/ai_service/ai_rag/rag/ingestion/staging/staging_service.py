"""Staging Service Layer for managing draft documents, chunks review, and approved snapshots."""

import hashlib
import json
import uuid
from pathlib import Path
from typing import Any, Optional, Union

import psycopg
from psycopg.types.json import Jsonb

from config.settings import ROOT
from rag.ingestion.docx import (
    DocType,
    ParsedDocumentResult,
    ReviewStatus,
    UnifiedDOCXParser,
)
from rag.ingestion.jobs.hs_graph_builder import (
    HierarchyValidationError,
    HSGraphBuilder,
    strip_doc_uuid_prefix,
)
from rag.utils.files import digest
from rag.vectordb.postgres import connect


class StagingService:
    """Manages the full lifecycle of documents and chunks in the Staging Area."""

    @classmethod
    def upload_and_parse(
        cls,
        file_path: Union[str, Path],
        document_no: Optional[str] = None,
        document_type: Optional[str] = None,
        effective_from: Optional[str] = None,
        effective_to: Optional[str] = None,
        user: str = "system",
    ) -> dict[str, Any]:
        path = Path(file_path).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"DOCX file not found: {path}")

        doc_id = str(uuid.uuid4())

        # 1. Parse using UnifiedDOCXParser
        parsed: ParsedDocumentResult = UnifiedDOCXParser.parse_file(
            file_path=path,
            explicit_type=document_type,
            document_no=document_no,
            document_id=doc_id,
        )

        # 2. Insert into PostgreSQL staging tables transactionally
        with connect() as conn, conn.transaction():
            # Insert document
            conn.execute(
                """
                INSERT INTO rag.staged_documents (
                    id, filename, document_no, document_type, file_sha256,
                    file_path, parser_version, status, total_nodes, total_chunks,
                    approved_chunks, excluded_chunks, effective_from, effective_to,
                    metadata, created_by
                ) VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s
                )
                """,
                (
                    doc_id,
                    parsed.filename,
                    parsed.document_no or document_no,
                    parsed.document_type.value,
                    parsed.file_sha256,
                    str(path),
                    "3.0.0",
                    "PARSED",
                    len(parsed.nodes),
                    len(parsed.chunks),
                    0,
                    0,
                    effective_from,
                    effective_to,
                    Jsonb(parsed.metadata),
                    user,
                ),
            )

            # Insert nodes with document-scoped IDs to guarantee global uniqueness
            for node in parsed.nodes:
                scoped_node_id = f"{doc_id}:{node.id}"
                scoped_parent_id = f"{doc_id}:{node.parent_id}" if node.parent_id else None
                conn.execute(
                    """
                    INSERT INTO rag.staged_nodes (
                        id, document_id, parent_node_id, node_type, node_level,
                        node_order, canonical_anchor, code, title, source_text,
                        source_location, breadcrumb, metadata
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, %s, %s
                    )
                    """,
                    (
                        scoped_node_id,
                        doc_id,
                        scoped_parent_id,
                        node.node_type.value,
                        node.node_level,
                        node.node_order,
                        node.canonical_anchor,
                        node.code,
                        node.title,
                        node.source_text,
                        Jsonb(node.source_location.to_dict()),
                        node.breadcrumb,
                        Jsonb(node.metadata),
                    ),
                )

            # Insert chunks with matching scoped node_id and unique scoped chunk_id
            for chunk in parsed.chunks:
                scoped_chunk_id = f"{doc_id}:{chunk.chunk_id}"
                scoped_chunk_node_id = f"{doc_id}:{chunk.node_id}"
                conn.execute(
                    """
                    INSERT INTO rag.staged_chunks (
                        id, document_id, node_id, chunk_index, chunk_type,
                        canonical_anchor, code, level, role, namespace,
                        source_text, edited_text, embedding_text, embedding_hash,
                        breadcrumb, source_location, review_status, revision,
                        confidence_score, validation_issues, metadata
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s
                    )
                    """,
                    (
                        scoped_chunk_id,
                        doc_id,
                        scoped_chunk_node_id,
                        chunk.chunk_index,
                        chunk.chunk_type.value,
                        chunk.canonical_anchor,
                        chunk.code,
                        chunk.level,
                        chunk.role,
                        chunk.namespace,
                        chunk.source_text,
                        chunk.edited_text,
                        chunk.embedding_text,
                        digest(chunk.embedding_text),
                        chunk.breadcrumb,
                        Jsonb(chunk.source_location.to_dict()),
                        chunk.review_status.value,
                        1,
                        chunk.confidence_score,
                        Jsonb([i.to_dict() for i in chunk.validation_issues]),
                        Jsonb(chunk.metadata),
                    ),
                )

        return {
            "id": doc_id,
            "document_id": doc_id,
            "filename": parsed.filename,
            "document_type": parsed.document_type.value,
            "document_no": parsed.document_no,
            "total_nodes": len(parsed.nodes),
            "total_chunks": len(parsed.chunks),
            "status": "PARSED",
        }

    @classmethod
    def list_documents(
        cls, status: Optional[str] = None, limit: int = 50, offset: int = 0
    ) -> list[dict[str, Any]]:
        with connect() as conn:
            query = "SELECT * FROM rag.staged_documents"
            params: list[Any] = []
            if status:
                query += " WHERE status = %s"
                params.append(status)
            query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    @classmethod
    def get_document(cls, doc_id: str) -> Optional[dict[str, Any]]:
        with connect() as conn:
            row = conn.execute(
                "SELECT * FROM rag.staged_documents WHERE id = %s", (doc_id,)
            ).fetchone()
            if not row:
                return None

            counts = conn.execute(
                """
                SELECT
                    COUNT(*) as total,
                    COUNT(*) FILTER (WHERE review_status = 'APPROVED') as approved,
                    COUNT(*) FILTER (WHERE review_status = 'EXCLUDED') as excluded,
                    COUNT(*) FILTER (WHERE review_status = 'PENDING_REVIEW') as pending,
                    COUNT(*) FILTER (WHERE review_status = 'NEEDS_REVIEW') as needs_review
                FROM rag.staged_chunks
                WHERE document_id = %s
                """,
                (doc_id,),
            ).fetchone()

            doc = dict(row)
            doc["chunk_stats"] = dict(counts) if counts else {}
            return doc

    @classmethod
    def get_nodes(cls, doc_id: str) -> list[dict[str, Any]]:
        """Fetch hierarchical AST nodes for a staged document."""
        with connect() as conn:
            rows = conn.execute(
                """
                SELECT id, document_id, parent_node_id, node_type, node_level,
                       node_order, canonical_anchor, code, title, source_text,
                       breadcrumb, metadata
                FROM rag.staged_nodes
                WHERE document_id = %s
                ORDER BY node_order ASC
                """,
                (doc_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    @classmethod
    def get_chunks(
        cls,
        doc_id: str,
        review_status: Optional[str] = None,
        chunk_type: Optional[str] = None,
        search_query: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        with connect() as conn:
            clauses = ["document_id = %s"]
            params: list[Any] = [doc_id]

            if review_status:
                clauses.append("review_status = %s")
                params.append(review_status)
            if chunk_type:
                clauses.append("chunk_type = %s")
                params.append(chunk_type)
            if search_query:
                clauses.append("(source_text ILIKE %s OR code ILIKE %s OR breadcrumb ILIKE %s)")
                q = f"%{search_query}%"
                params.extend([q, q, q])

            where_str = " AND ".join(clauses)
            query = f"""
                SELECT * FROM rag.staged_chunks
                WHERE {where_str}
                ORDER BY chunk_index ASC
                LIMIT %s OFFSET %s
            """
            params.extend([limit, offset])
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    @classmethod
    def update_chunk(
        cls,
        chunk_id: str,
        edited_text: str,
        change_reason: str = "Manual edit during staging review",
        user: str = "system",
    ) -> dict[str, Any]:
        with connect() as conn, conn.transaction():
            old_chunk = conn.execute(
                "SELECT * FROM rag.staged_chunks WHERE id = %s", (chunk_id,)
            ).fetchone()
            if not old_chunk:
                raise ValueError(f"Chunk not found: {chunk_id}")

            new_revision = old_chunk["revision"] + 1

            # Update embedding text to incorporate edited text
            doc_no = old_chunk["metadata"].get("document_no") or "Tài liệu"
            new_embedding_text = f"{doc_no} | {old_chunk['breadcrumb']} | {edited_text.strip()}"

            conn.execute(
                """
                UPDATE rag.staged_chunks
                SET
                    edited_text = %s,
                    embedding_text = %s,
                    embedding_hash = %s,
                    review_status = 'APPROVED',
                    revision = %s,
                    reviewed_by = %s,
                    reviewed_at = clock_timestamp(),
                    updated_at = clock_timestamp()
                WHERE id = %s
                """,
                (
                    edited_text.strip(),
                    new_embedding_text,
                    digest(new_embedding_text),
                    new_revision,
                    user,
                    chunk_id,
                ),
            )

            # Record audit revision
            conn.execute(
                """
                INSERT INTO rag.staged_chunk_revisions (
                    chunk_id, revision_no, old_value, new_value, change_reason, changed_by
                ) VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    chunk_id,
                    new_revision,
                    Jsonb(
                        {
                            "source_text": old_chunk["source_text"],
                            "edited_text": old_chunk["edited_text"],
                            "embedding_text": old_chunk["embedding_text"],
                        }
                    ),
                    Jsonb(
                        {
                            "edited_text": edited_text.strip(),
                            "embedding_text": new_embedding_text,
                        }
                    ),
                    change_reason,
                    user,
                ),
            )

            # Update document stats
            cls._recalculate_doc_stats(conn, old_chunk["document_id"])
            return {"chunk_id": chunk_id, "revision": new_revision, "status": "APPROVED"}

    @classmethod
    def review_chunk(
        cls,
        chunk_id: str,
        action: str,  # 'APPROVE', 'EXCLUDE', 'NEEDS_REVIEW'
        user: str = "system",
    ) -> dict[str, Any]:
        status_map = {
            "APPROVE": "APPROVED",
            "EXCLUDE": "EXCLUDED",
            "NEEDS_REVIEW": "NEEDS_REVIEW",
        }
        new_status = status_map.get(action.upper())
        if not new_status:
            raise ValueError(f"Invalid review action: {action}. Must be APPROVE, EXCLUDE, or NEEDS_REVIEW.")

        with connect() as conn, conn.transaction():
            chunk = conn.execute(
                "SELECT document_id FROM rag.staged_chunks WHERE id = %s", (chunk_id,)
            ).fetchone()
            if not chunk:
                raise ValueError(f"Chunk not found: {chunk_id}")

            conn.execute(
                """
                UPDATE rag.staged_chunks
                SET review_status = %s, reviewed_by = %s, reviewed_at = clock_timestamp(), updated_at = clock_timestamp()
                WHERE id = %s
                """,
                (new_status, user, chunk_id),
            )
            cls._recalculate_doc_stats(conn, chunk["document_id"])
            return {"chunk_id": chunk_id, "review_status": new_status}

    @classmethod
    def review_all_chunks(
        cls,
        doc_id: str,
        action: str = "APPROVE",
        user: str = "system",
    ) -> dict[str, Any]:
        new_status = "APPROVED" if action.upper() == "APPROVE" else "EXCLUDED"
        with connect() as conn, conn.transaction():
            res = conn.execute(
                """
                UPDATE rag.staged_chunks
                SET review_status = %s, reviewed_by = %s, reviewed_at = clock_timestamp(), updated_at = clock_timestamp()
                WHERE document_id = %s AND review_status = 'PENDING_REVIEW'
                """,
                (new_status, user, doc_id),
            )
            cls._recalculate_doc_stats(conn, doc_id)
            return {"document_id": doc_id, "action": action, "updated_count": res.rowcount}

    @staticmethod
    def _serialize_staged_chunks(approved_chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        snapshot_records = []
        for r in approved_chunks:
            clean_chunk_id = strip_doc_uuid_prefix(r["id"])
            clean_node_id = strip_doc_uuid_prefix(r["node_id"])
            snapshot_records.append(
                {
                    "id": clean_chunk_id,
                    "node_id": clean_node_id,
                    "chunk_type": r["chunk_type"],
                    "code": r["code"],
                    "level": r["level"],
                    "role": r["role"],
                    "namespace": r["namespace"],
                    "source_text": r["edited_text"] or r["source_text"],
                    "embedding_text": r["embedding_text"],
                    "breadcrumb": r["breadcrumb"],
                    "source_location": r["source_location"],
                    "metadata": r["metadata"],
                }
            )
        return snapshot_records

    @staticmethod
    def _serialize_staged_nodes(staged_nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        serialized = []
        for n in staged_nodes:
            serialized.append(
                {
                    "id": strip_doc_uuid_prefix(n["id"]),
                    "parent_node_id": strip_doc_uuid_prefix(n.get("parent_node_id")) or None,
                    "node_type": n["node_type"],
                    "node_level": n["node_level"],
                    "node_order": n["node_order"],
                    "canonical_anchor": n.get("canonical_anchor"),
                    "code": n.get("code"),
                    "title": n.get("title"),
                    "source_text": n.get("source_text"),
                    "source_location": n.get("source_location") or {},
                    "breadcrumb": n.get("breadcrumb") or "",
                    "metadata": n.get("metadata") or {},
                }
            )
        return serialized

    @staticmethod
    def _save_validation_report(doc_id: str, report: dict[str, Any]) -> None:
        with connect() as conn, conn.transaction():
            conn.execute(
                """
                UPDATE rag.staged_documents
                SET metadata = COALESCE(metadata, '{}'::jsonb) || jsonb_build_object('hierarchy_validation', %s::jsonb)
                WHERE id = %s
                """,
                (Jsonb(report), doc_id),
            )

    @classmethod
    def validate_staging_hierarchy(
        cls,
        doc_id: str,
        *,
        include_pending: bool = True,
    ) -> dict[str, Any]:
        """Validate HS hierarchy of a staged document before approval/snapshot."""
        with connect() as conn:
            doc = conn.execute(
                "SELECT * FROM rag.staged_documents WHERE id = %s", (doc_id,)
            ).fetchone()
            if not doc:
                raise ValueError(f"Document not found: {doc_id}")

            nodes = conn.execute(
                "SELECT * FROM rag.staged_nodes WHERE document_id = %s ORDER BY node_order ASC",
                (doc_id,),
            ).fetchall()

            if include_pending:
                chunks = conn.execute(
                    """
                    SELECT * FROM rag.staged_chunks
                    WHERE document_id = %s AND review_status <> 'EXCLUDED'
                    ORDER BY chunk_index ASC
                    """,
                    (doc_id,),
                ).fetchall()
            else:
                chunks = conn.execute(
                    """
                    SELECT * FROM rag.staged_chunks
                    WHERE document_id = %s AND review_status = 'APPROVED'
                    ORDER BY chunk_index ASC
                    """,
                    (doc_id,),
                ).fetchall()

        doc_dict = dict(doc)
        serialized_chunks = cls._serialize_staged_chunks([dict(c) for c in chunks])
        serialized_nodes = cls._serialize_staged_nodes([dict(n) for n in nodes])

        # Filter staged_nodes to match active (non-excluded) structural branches if any chunks were excluded
        active_node_ids = {c["node_id"] for c in serialized_chunks if c.get("node_id")}
        filtered_nodes = [
            n
            for n in serialized_nodes
            if n["node_type"] == "PART"
            or n["id"] in active_node_ids
            or n["node_type"] not in ("HEADING", "SUBHEADING", "AHTN_ENTRY", "BRANCH_CONTEXT", "CHAPTER_NOTE", "SECTION_NOTE", "SUBHEADING_NOTE")
        ]

        report = HSGraphBuilder.verify_hs_hierarchy(
            staged_chunks=serialized_chunks,
            staged_nodes=filtered_nodes,
            document_meta={
                "id": str(doc_dict["id"]),
                "filename": doc_dict["filename"],
                "file_sha256": str(doc_dict["file_sha256"]).strip(),
                "document_type": doc_dict["document_type"],
                "document_no": doc_dict.get("document_no"),
                "title": (doc_dict.get("metadata") or {}).get("title"),
            },
        )
        cls._save_validation_report(doc_id, report)
        return report

    @classmethod
    def create_approved_snapshot(
        cls, doc_id: str, user: str = "system"
    ) -> dict[str, Any]:
        """Creates an immutable snapshot artifact (chunks + AST nodes) ready for ingestion."""
        with connect() as conn:
            doc = conn.execute(
                "SELECT * FROM rag.staged_documents WHERE id = %s", (doc_id,)
            ).fetchone()
            if not doc:
                raise ValueError(f"Document not found: {doc_id}")

            pending = conn.execute(
                "SELECT COUNT(*) as count FROM rag.staged_chunks WHERE document_id = %s AND review_status IN ('PENDING_REVIEW', 'NEEDS_REVIEW')",
                (doc_id,),
            ).fetchone()
            if pending and pending["count"] > 0:
                raise ValueError(
                    f"Cannot approve document with {pending['count']} pending/unreviewed chunks. Review or approve all first."
                )

            approved_chunks = conn.execute(
                """
                SELECT * FROM rag.staged_chunks
                WHERE document_id = %s AND review_status = 'APPROVED'
                ORDER BY chunk_index ASC
                """,
                (doc_id,),
            ).fetchall()
            if not approved_chunks:
                raise ValueError("No approved chunks to snapshot (all chunks might be excluded).")

            staged_nodes = conn.execute(
                """
                SELECT * FROM rag.staged_nodes
                WHERE document_id = %s
                ORDER BY node_order ASC
                """,
                (doc_id,),
            ).fetchall()

        doc_dict = dict(doc)
        snapshot_records = cls._serialize_staged_chunks([dict(r) for r in approved_chunks])
        serialized_nodes = cls._serialize_staged_nodes([dict(n) for n in staged_nodes])

        active_node_ids = {c["node_id"] for c in snapshot_records if c.get("node_id")}
        filtered_nodes = [
            n
            for n in serialized_nodes
            if n["node_type"] == "PART"
            or n["id"] in active_node_ids
            or n["node_type"] not in ("HEADING", "SUBHEADING", "AHTN_ENTRY", "BRANCH_CONTEXT", "CHAPTER_NOTE", "SECTION_NOTE", "SUBHEADING_NOTE")
        ]

        doc_meta = {
            "id": str(doc_dict["id"]),
            "filename": doc_dict["filename"],
            "file_sha256": str(doc_dict["file_sha256"]).strip(),
            "document_type": doc_dict["document_type"],
            "document_no": doc_dict.get("document_no"),
            "title": (doc_dict.get("metadata") or {}).get("title"),
        }

        validation_report = HSGraphBuilder.verify_hs_hierarchy(
            staged_chunks=snapshot_records,
            staged_nodes=filtered_nodes,
            document_meta=doc_meta,
        )
        cls._save_validation_report(doc_id, validation_report)
        if not validation_report["valid"]:
            failed_codes = [item["code"] for item in validation_report["invalid_items"][:10]]
            raise HierarchyValidationError(
                f"HS hierarchy verification failed for {validation_report['invalid_hs8']} entries (codes: {', '.join(failed_codes)}). Please fix in Staging before approving.",
                validation_report,
            )

        snapshot_payload = {
            "schema_version": 2,
            "document": doc_meta,
            "nodes": filtered_nodes,
            "chunks": snapshot_records,
        }

        raw_json = json.dumps(snapshot_payload, sort_keys=True, default=str)
        snapshot_hash = hashlib.sha256(raw_json.encode("utf-8")).hexdigest()

        snap_id = str(uuid.uuid4())
        with connect() as conn, conn.transaction():
            conn.execute(
                """
                INSERT INTO rag.approved_snapshots (
                    id, staged_document_id, snapshot_hash, total_records, snapshot_data, approved_by
                ) VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    snap_id,
                    doc_id,
                    snapshot_hash,
                    len(snapshot_records),
                    Jsonb(snapshot_payload),
                    user,
                ),
            )

            conn.execute(
                """
                UPDATE rag.staged_documents
                SET status = 'APPROVED', reviewed_by = %s, reviewed_at = clock_timestamp()
                WHERE id = %s
                """,
                (user, doc_id),
            )

        return {
            "snapshot_id": snap_id,
            "document_id": doc_id,
            "snapshot_hash": snapshot_hash,
            "total_records": len(snapshot_records),
            "total_nodes": len(filtered_nodes),
            "schema_version": 2,
            "hierarchy_validation": validation_report,
            "status": "APPROVED",
        }

    @staticmethod
    def _recalculate_doc_stats(conn: psycopg.Connection, doc_id: str) -> None:
        stats = conn.execute(
            """
            SELECT
                COUNT(*) FILTER (WHERE review_status = 'APPROVED') as approved,
                COUNT(*) FILTER (WHERE review_status = 'EXCLUDED') as excluded
            FROM rag.staged_chunks
            WHERE document_id = %s
            """,
            (doc_id,),
        ).fetchone()

        if stats:
            conn.execute(
                """
                UPDATE rag.staged_documents
                SET approved_chunks = %s, excluded_chunks = %s, status = 'IN_REVIEW'
                WHERE id = %s AND status = 'PARSED'
                """,
                (stats["approved"], stats["excluded"], doc_id),
            )
