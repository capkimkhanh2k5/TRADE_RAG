"""Graph Builder & Hierarchy Verifier for Staged DOCX Documents (HS & Legal).

Constructs canonical graph nodes and edges (`CONTAINS`, `CONTEXT_FOR`,
`HAS_LEGAL_NOTE`, `CONSTRAINED_BY`, `REFERENCES_CODE`) directly from staged
AST nodes and approved chunks so both PostgreSQL GraphContext and Apache AGE
remain strictly consistent.
"""

import json
import re
from typing import Any, Optional

from rag.utils.canonical_id import normalize_document_key
from rag.utils.files import digest


class HierarchyValidationError(ValueError):
    """Raised when staged HS nomenclature fails GraphContext hierarchy verification."""

    def __init__(self, message: str, validation_report: dict[str, Any]) -> None:
        super().__init__(message)
        self.validation_report = validation_report

    def to_dict(self) -> dict[str, Any]:
        return {
            "error_code": "HS_HIERARCHY_INVALID",
            "message": str(self),
            **self.validation_report,
        }


def strip_doc_uuid_prefix(raw_id: Optional[str]) -> str:
    """Strip `<36-char-uuid>:` document scope prefix from staged IDs if present."""
    if not raw_id:
        return ""
    s = str(raw_id)
    if ":" in s:
        pfx, rest = s.split(":", 1)
        if len(pfx) == 36 and "-" in pfx:
            return rest
    return s


def _safe_age_props(node_type: str, node_level: Optional[int], role: Optional[str]) -> tuple[str, str]:
    """Return `(age_vertex_label, graph_type)` aligned with `age_adapter.py`."""
    nt = (node_type or "").upper()
    if nt == "PART":
        return "Section", "section"
    if nt == "CHAPTER":
        return "Chapter", "chapter"
    if nt == "HEADING":
        return "Heading", "heading"
    if nt == "SUBHEADING":
        return "Subheading", "subheading"
    if nt == "AHTN_ENTRY":
        return "TariffNode", "tariff_entry"
    if nt == "BRANCH_CONTEXT":
        return "BranchContext", "context"
    if nt in ("SECTION_NOTE", "CHAPTER_NOTE", "SUBHEADING_NOTE"):
        return "LegalNote", "note"
    if nt in ("DOCUMENT", "ANNEX"):
        return "LegalDocument", "legal_document"
    if nt == "ARTICLE":
        return "LegalArticle", "legal_article"
    if node_level == 2:
        return "Chapter", "chapter"
    if node_level == 4:
        return "Heading", "heading"
    if node_level == 6:
        return "Subheading", "subheading"
    if role == "context":
        return "BranchContext", "context"
    return "TariffNode", "legal_clause" if role == "evidence" else "item"


def _make_edge(
    source: str,
    relation: str,
    target: str,
    metadata: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    return {
        "id": "STAGED_EDGE:" + digest((source, relation, target))[:24],
        "source": source,
        "relation": relation,
        "target": target,
        "metadata": metadata or {},
    }


def _dedup_edges(
    edges: list[dict[str, Any]],
    valid_source_ids: set[str],
    valid_target_ids: set[str] | None = None,
) -> list[dict[str, Any]]:
    allowed_targets = valid_target_ids if valid_target_ids is not None else valid_source_ids
    unique: dict[tuple[str, str, str], dict[str, Any]] = {}
    for e in edges:
        src, rel, tgt = e["source"], e["relation"], e["target"]
        if src not in valid_source_ids or tgt not in allowed_targets or src == tgt:
            continue
        key = (src, rel, tgt)
        if key not in unique:
            unique[key] = {
                "id": e.get("id") or ("STAGED_EDGE:" + digest(key)[:24]),
                "source": src,
                "relation": rel,
                "target": tgt,
                "metadata": e.get("metadata") or {},
            }
    return list(unique.values())


class HSGraphBuilder:
    """Builds records, graph nodes, and typed edges from staged AST nodes & chunks."""

    _REF_HEADING_RE = re.compile(r"(?:nhóm|heading)\s+(\d{2}\.\d{2})\b", re.IGNORECASE)
    _REF_SUBHEADING_RE = re.compile(r"(?:phân\s+nhóm|subheading)\s+(\d{4}\.\d{2})\b", re.IGNORECASE)

    @classmethod
    def build_records_and_graph(
        cls,
        *,
        staged_chunks: list[dict[str, Any]],
        staged_nodes: list[dict[str, Any]] | None = None,
        document_meta: dict[str, Any] | None = None,
        existing_nodes_for_refs: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Materialize canonical chunk records, graph nodes, and typed edges."""
        doc_meta = document_meta or {}
        staged_nodes = staged_nodes or []

        fallback_doc_no = doc_meta.get("document_no")
        doc_slug = normalize_document_key(fallback_doc_no, default_fallback="docx_staged")
        doc_type = str(doc_meta.get("document_type") or "")
        staged_doc_id = str(doc_meta.get("id") or doc_meta.get("staged_document_id") or "")
        file_sha256 = str(doc_meta.get("file_sha256") or "")
        doc_label = fallback_doc_no or doc_meta.get("filename") or doc_slug

        # 1. Index staged AST nodes by clean node_id
        ast_by_id: dict[str, dict[str, Any]] = {}
        for sn in staged_nodes:
            clean_nid = strip_doc_uuid_prefix(sn.get("id"))
            if not clean_nid:
                continue
            parent_nid = strip_doc_uuid_prefix(sn.get("parent_node_id")) or None
            ast_by_id[clean_nid] = {
                **sn,
                "clean_id": clean_nid,
                "clean_parent_id": parent_nid,
                "metadata": dict(sn.get("metadata") or {}),
            }

        # 2. Map staged_node_id -> canonical record/chunk & build new_records
        new_records: list[dict[str, Any]] = []
        node_to_graph_id: dict[str, str] = {}
        record_by_node_id: dict[str, dict[str, Any]] = {}
        nodes_by_id: dict[str, dict[str, Any]] = {}

        for r in staged_chunks:
            record_id = strip_doc_uuid_prefix(r.get("id"))
            raw_node_id = strip_doc_uuid_prefix(r.get("node_id"))
            loc = dict(r.get("source_location") or {})
            if file_sha256 and "sha256" not in loc:
                loc["sha256"] = file_sha256
            if doc_label and "document" not in loc:
                loc["document"] = doc_label

            meta = dict(r.get("metadata") or {})
            raw_doc_no = meta.get("document_no") or fallback_doc_no
            rec_slug = normalize_document_key(raw_doc_no, default_fallback=doc_slug)
            if rec_slug:
                doc_slug = rec_slug

            code = r.get("code")
            level = r.get("level")
            clean_code = str(code).strip() if code else None
            is_digit_code = bool(clean_code and clean_code.isdigit())

            chapter = meta.get("chapter") or (clean_code[:2] if is_digit_code and len(clean_code) >= 2 else None)
            heading = meta.get("heading") or (clean_code[:4] if is_digit_code and len(clean_code) >= 4 else None)
            hs6 = meta.get("hs6") or (clean_code[:6] if is_digit_code and len(clean_code) >= 6 else None)
            ahtn8 = clean_code if (level == 8 and is_digit_code and len(clean_code) == 8) else None
            section = meta.get("section")
            ast_node_type = str(meta.get("node_type") or "")
            if not ast_node_type and raw_node_id in ast_by_id:
                ast_node_type = str(ast_by_id[raw_node_id].get("node_type") or "")

            source_text = r.get("edited_text") or r.get("source_text") or ""
            embedding_text = r.get("embedding_text") or source_text

            enriched_meta = {
                **meta,
                "document_key": rec_slug,
                "staged_document_id": staged_doc_id or meta.get("staged_document_id"),
                "section": section,
                "chapter": chapter,
                "heading": heading,
                "hs6": hs6,
                "parent_node_id": meta.get("parent_node_id")
                or (ast_by_id[raw_node_id]["clean_parent_id"] if raw_node_id in ast_by_id else None),
            }

            rec = {
                "id": record_id,
                "dataset": rec_slug,
                "role": r["role"],
                "code": clean_code,
                "level": level,
                "chapter": chapter,
                "heading": heading,
                "source_text": source_text,
                "embedding_text": embedding_text,
                "lexical_text": embedding_text,
                "metadata": enriched_meta,
                "locator": loc,
                "effective_from": meta.get("effective_from"),
                "effective_to": meta.get("effective_to"),
                "namespace": r["namespace"],
                "chunk_type": r["chunk_type"],
                "section": section,
                "hs6": hs6,
                "ahtn8": ahtn8,
                "source": loc,
                "legal_status": meta.get("legal_status", "VALID"),
                "input_hash": digest(embedding_text),
            }
            new_records.append(rec)

            if raw_node_id:
                node_to_graph_id[raw_node_id] = record_id
                record_by_node_id[raw_node_id] = rec

            age_label, graph_type = _safe_age_props(ast_node_type, level, r["role"])
            node_md: dict[str, Any] = {
                **enriched_meta,
                "type": graph_type,
                "age_label": age_label,
                "chunk_type": r["chunk_type"],
                "role": r["role"],
                "code": clean_code,
                "code_compact": clean_code,
                "level": level,
                "label": clean_code or (meta.get("title") or source_text)[:60],
                "description": source_text[:200],
                "source_text": source_text,
                "locator": loc,
                "document_key": rec_slug,
            }
            if graph_type == "context":
                node_md["depth"] = meta.get("dash_depth") or meta.get("dash_count") or 1
            nodes_by_id[record_id] = {"id": record_id, "metadata": node_md}

        # 3. Materialize structural AST nodes that were not emitted as chunks (e.g. PART, legal ARTICLE/DOCUMENT)
        is_hs_doc = doc_type in ("HS_NOMENCLATURE", "TARIFF_SCHEDULE") or (
            bool(new_records) and all(r.get("namespace") == "hs_classification" for r in new_records)
        )

        for nid, sn in ast_by_id.items():
            if nid in node_to_graph_id:
                continue
            nt = str(sn.get("node_type") or "")
            if nt == "DOCUMENT" and is_hs_doc:
                continue
            sn_code = sn.get("code")
            sn_meta = sn.get("metadata") or {}
            sn_sec = sn_meta.get("section") or (sn_code if nt == "PART" else None)
            sn_chap = sn_meta.get("chapter") or (sn_code if nt == "CHAPTER" else None)
            if nt == "PART" and sn_code:
                gid = f"hs:{doc_slug}:sec_{sn_code}"
            elif nt == "CHAPTER" and sn_code:
                gid = f"hs:{doc_slug}:chap_{sn_code}"
            elif nt == "HEADING" and sn_code:
                gid = f"hs:{doc_slug}:hs4_{sn_code}"
            elif nt == "SUBHEADING" and sn_code:
                gid = f"hs:{doc_slug}:hs6_{sn_code}"
            else:
                gid = f"{'hs' if is_hs_doc else 'legal'}:{doc_slug}:{nid}"

            node_to_graph_id[nid] = gid
            age_label, graph_type = _safe_age_props(nt, sn.get("node_level"), sn_meta.get("role"))
            src_txt = sn.get("source_text") or sn.get("title") or gid
            loc = dict(sn.get("source_location") or {})
            if file_sha256 and "sha256" not in loc:
                loc["sha256"] = file_sha256
            if doc_label and "document" not in loc:
                loc["document"] = doc_label
            nodes_by_id[gid] = {
                "id": gid,
                "metadata": {
                    **sn_meta,
                    "type": graph_type,
                    "age_label": age_label,
                    "node_type": nt,
                    "code": sn_code,
                    "code_compact": sn_code,
                    "level": sn.get("node_level"),
                    "section": sn_sec,
                    "chapter": sn_chap,
                    "role": sn_meta.get("role") or "scope",
                    "label": sn.get("title") or sn_code or nid,
                    "description": str(src_txt)[:200],
                    "source_text": src_txt,
                    "locator": loc,
                    "document_key": doc_slug,
                    "staged_document_id": staged_doc_id,
                },
            }

        # 4. Build graph edges
        edges: list[dict[str, Any]] = []
        if is_hs_doc and ast_by_id:
            edges.extend(
                cls._build_hs_edges(
                    doc_slug=doc_slug,
                    staged_doc_id=staged_doc_id,
                    ast_by_id=ast_by_id,
                    node_to_graph_id=node_to_graph_id,
                    nodes_by_id=nodes_by_id,
                    new_records=new_records,
                    existing_nodes_for_refs=existing_nodes_for_refs or [],
                )
            )
        elif is_hs_doc and not ast_by_id:
            # Fallback if v1 snapshot lacks staged_nodes: wire from record parent_node_id / metadata
            edges.extend(
                cls._build_hs_edges_from_records_only(
                    doc_slug=doc_slug,
                    staged_doc_id=staged_doc_id,
                    new_records=new_records,
                    nodes_by_id=nodes_by_id,
                )
            )
        else:
            edges.extend(
                cls._build_legal_edges(
                    doc_slug=doc_slug,
                    doc_meta=doc_meta,
                    ast_by_id=ast_by_id,
                    node_to_graph_id=node_to_graph_id,
                    nodes_by_id=nodes_by_id,
                    new_records=new_records,
                    existing_nodes_for_refs=existing_nodes_for_refs or [],
                )
            )

        existing_ref_ids = {
            n["id"] for n in (existing_nodes_for_refs or []) if n.get("id")
        }
        deduped_edges = _dedup_edges(
            edges,
            set(nodes_by_id.keys()),
            set(nodes_by_id.keys()) | existing_ref_ids,
        )
        return {
            "records": new_records,
            "nodes": list(nodes_by_id.values()),
            "edges": deduped_edges,
            "dataset_slug": doc_slug,
            "is_hs": is_hs_doc,
        }

    @classmethod
    def _build_hs_edges(
        cls,
        *,
        doc_slug: str,
        staged_doc_id: str,
        ast_by_id: dict[str, dict[str, Any]],
        node_to_graph_id: dict[str, str],
        nodes_by_id: dict[str, dict[str, Any]],
        new_records: list[dict[str, Any]],
        existing_nodes_for_refs: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        edges: list[dict[str, Any]] = []
        base_meta = {"document_key": doc_slug, "basis": "STAGED_AST_HIERARCHY"}

        def _ancestors_ast(nid: str) -> list[dict[str, Any]]:
            chain: list[dict[str, Any]] = []
            seen = {nid}
            curr = ast_by_id.get(nid, {}).get("clean_parent_id")
            while curr and curr in ast_by_id and curr not in seen:
                seen.add(curr)
                chain.append(ast_by_id[curr])
                curr = ast_by_id[curr].get("clean_parent_id")
            return chain

        # Track derived HS6 nodes already created
        derived_hs6_ids: dict[str, str] = {}

        # A. Structural CONTAINS hierarchy + CONTEXT_FOR branch bindings
        for nid, sn in ast_by_id.items():
            gid = node_to_graph_id.get(nid)
            if not gid or gid not in nodes_by_id:
                continue
            nt = str(sn.get("node_type") or "")
            parent_nid = sn.get("clean_parent_id")
            parent_gid = node_to_graph_id.get(parent_nid) if parent_nid else None

            if nt == "CHAPTER":
                if parent_gid and ast_by_id.get(parent_nid, {}).get("node_type") == "PART":
                    edges.append(_make_edge(parent_gid, "CONTAINS", gid, base_meta))

            elif nt == "HEADING":
                if parent_gid and parent_gid in nodes_by_id:
                    edges.append(_make_edge(parent_gid, "CONTAINS", gid, base_meta))

            elif nt == "SUBHEADING":
                # Explicit 6-digit subheading: attach directly under its non-context HS4 ancestor
                ancs = _ancestors_ast(nid)
                for a in ancs:
                    if a.get("node_type") == "BRANCH_CONTEXT":
                        ctx_gid = node_to_graph_id.get(a["clean_id"])
                        if ctx_gid:
                            depth = (a.get("metadata") or {}).get("dash_depth") or 1
                            edges.append(
                                _make_edge(
                                    ctx_gid,
                                    "CONTEXT_FOR",
                                    gid,
                                    {**base_meta, "depth": depth, "basis": "DOCX_DASH_HIERARCHY"},
                                )
                            )
                hs4_anc = next((a for a in ancs if a.get("node_type") == "HEADING"), None)
                if hs4_anc and node_to_graph_id.get(hs4_anc["clean_id"]):
                    edges.append(
                        _make_edge(node_to_graph_id[hs4_anc["clean_id"]], "CONTAINS", gid, base_meta)
                    )
                elif parent_gid and parent_gid in nodes_by_id:
                    edges.append(_make_edge(parent_gid, "CONTAINS", gid, base_meta))

            elif nt == "AHTN_ENTRY":
                code = str(sn.get("code") or "")
                ancs = _ancestors_ast(nid)

                # Attach all ancestor BRANCH_CONTEXT rows via CONTEXT_FOR
                for a in ancs:
                    if a.get("node_type") == "BRANCH_CONTEXT":
                        ctx_gid = node_to_graph_id.get(a["clean_id"])
                        if ctx_gid:
                            depth = (a.get("metadata") or {}).get("dash_depth") or 1
                            edges.append(
                                _make_edge(
                                    ctx_gid,
                                    "CONTEXT_FOR",
                                    gid,
                                    {**base_meta, "depth": depth, "basis": "DOCX_DASH_HIERARCHY"},
                                )
                            )

                # Determine true HS taxonomy ancestors (skipping BRANCH_CONTEXT)
                hs4_ancs = [a for a in ancs if a.get("node_type") == "HEADING"]
                hs6_ancs = [a for a in ancs if a.get("node_type") == "SUBHEADING" and a.get("code")]
                nearest_hs4 = hs4_ancs[0] if hs4_ancs else None
                nearest_hs6 = hs6_ancs[0] if hs6_ancs else None

                if nearest_hs6:
                    hs6_gid = node_to_graph_id.get(nearest_hs6["clean_id"])
                    if hs6_gid:
                        edges.append(_make_edge(hs6_gid, "CONTAINS", gid, base_meta))
                elif (
                    len(code) == 8
                    and code.isdigit()
                    and nearest_hs4
                    and nearest_hs4.get("code") == code[:4]
                    and all(a.get("code") is None or code.startswith(str(a.get("code"))) for a in hs4_ancs)
                ):
                    # Synthesize virtual navigation HS6 node only when HS4 prefix cleanly matches
                    hs6_code = code[:6]
                    hs4_gid = node_to_graph_id.get(nearest_hs4["clean_id"])
                    derived_gid = derived_hs6_ids.get(hs6_code)
                    if not derived_gid:
                        derived_gid = f"hs:{doc_slug}:DERIVED_HS6_{hs6_code}"
                        derived_hs6_ids[hs6_code] = derived_gid
                        sec_code = (sn.get("metadata") or {}).get("section") or (nearest_hs4.get("metadata") or {}).get("section")
                        nodes_by_id[derived_gid] = {
                            "id": derived_gid,
                            "metadata": {
                                "type": "subheading",
                                "age_label": "Subheading",
                                "code": hs6_code,
                                "code_compact": hs6_code,
                                "level": 6,
                                "section": sec_code,
                                "chapter": code[:2],
                                "heading": code[:4],
                                "virtual": True,
                                "navigation_only": True,
                                "role": "navigation",
                                "label": f"{hs6_code[:4]}.{hs6_code[4:]}",
                                "description": f"Derived HS6 navigation node for {hs6_code}",
                                "document_key": doc_slug,
                                "staged_document_id": staged_doc_id,
                            },
                        }
                        if hs4_gid:
                            edges.append(_make_edge(hs4_gid, "CONTAINS", derived_gid, {**base_meta, "derived_hs6": True}))
                    edges.append(_make_edge(derived_gid, "CONTAINS", gid, {**base_meta, "derived_hs6": True}))
                elif nearest_hs4 and node_to_graph_id.get(nearest_hs4["clean_id"]):
                    # Preserve malformed branch edge so GraphContext flags mismatch instead of hiding it
                    edges.append(_make_edge(node_to_graph_id[nearest_hs4["clean_id"]], "CONTAINS", gid, base_meta))
                elif parent_gid and parent_gid in nodes_by_id:
                    edges.append(_make_edge(parent_gid, "CONTAINS", gid, base_meta))

        # B. Legal Notes: HAS_LEGAL_NOTE (scope -> note) & CONSTRAINED_BY (tariff nodes -> note)
        note_nodes = [
            (nid, sn)
            for nid, sn in ast_by_id.items()
            if sn.get("node_type") in ("SECTION_NOTE", "CHAPTER_NOTE", "SUBHEADING_NOTE")
        ]
        for note_nid, note_sn in note_nodes:
            note_gid = node_to_graph_id.get(note_nid)
            if not note_gid or note_gid not in nodes_by_id:
                continue
            note_sec = (note_sn.get("metadata") or {}).get("section")
            note_chap = (note_sn.get("metadata") or {}).get("chapter")
            parent_nid = note_sn.get("clean_parent_id")
            parent_gid = node_to_graph_id.get(parent_nid) if parent_nid else None
            if parent_gid and parent_gid in nodes_by_id:
                edges.append(_make_edge(parent_gid, "HAS_LEGAL_NOTE", note_gid, base_meta))

            # Constrain matching tariff scope entries within the note's Section or Chapter
            for target_nid, target_sn in ast_by_id.items():
                t_nt = target_sn.get("node_type")
                if t_nt not in ("HEADING", "SUBHEADING", "AHTN_ENTRY"):
                    continue
                t_gid = node_to_graph_id.get(target_nid)
                if not t_gid or t_gid not in nodes_by_id:
                    continue
                t_meta = target_sn.get("metadata") or {}
                t_chap = t_meta.get("chapter") or (str(target_sn.get("code") or "")[:2] or None)
                t_sec = t_meta.get("section")
                if note_chap and t_chap == note_chap:
                    edges.append(_make_edge(t_gid, "CONSTRAINED_BY", note_gid, base_meta))
                elif not note_chap and note_sec and t_sec == note_sec:
                    edges.append(_make_edge(t_gid, "CONSTRAINED_BY", note_gid, base_meta))

            # Also constrain synthesized DERIVED_HS6 nodes in the same chapter/section
            for d_gid, d_node in nodes_by_id.items():
                d_md = d_node.get("metadata") or {}
                if not d_md.get("virtual"):
                    continue
                if (note_chap and d_md.get("chapter") == note_chap) or (
                    not note_chap and note_sec and d_md.get("section") == note_sec
                ):
                    edges.append(_make_edge(d_gid, "CONSTRAINED_BY", note_gid, base_meta))

            # C. Cross-references from note text to headings/subheadings (REFERENCES_CODE)
            ref_lookup: dict[str, str] = {}
            for gid, n in nodes_by_id.items():
                md = n.get("metadata") or {}
                c = md.get("code") or md.get("code_compact")
                if c:
                    ref_lookup.setdefault(str(c), gid)
            for en in existing_nodes_for_refs:
                md = en.get("metadata") or {}
                c = md.get("code") or md.get("code_compact") or md.get("hs.code_compact")
                if c and str(c) not in ref_lookup:
                    ref_lookup[str(c)] = en["id"]

            note_text = str(note_sn.get("source_text") or "")
            for m in cls._REF_HEADING_RE.finditer(note_text):
                ref_code = m.group(1).replace(".", "")
                tgt = ref_lookup.get(ref_code)
                if tgt:
                    edges.append(_make_edge(note_gid, "REFERENCES_CODE", tgt, {**base_meta, "ref_code": ref_code}))
            for m in cls._REF_SUBHEADING_RE.finditer(note_text):
                ref_code = m.group(1).replace(".", "")
                tgt = ref_lookup.get(ref_code)
                if tgt:
                    edges.append(_make_edge(note_gid, "REFERENCES_CODE", tgt, {**base_meta, "ref_code": ref_code}))

        return edges

    @classmethod
    def _build_hs_edges_from_records_only(
        cls,
        *,
        doc_slug: str,
        staged_doc_id: str,
        new_records: list[dict[str, Any]],
        nodes_by_id: dict[str, dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Fallback HS graph wiring when reading a v1 snapshot without staged_nodes."""
        edges: list[dict[str, Any]] = []
        base_meta = {"document_key": doc_slug, "basis": "STAGED_RECORD_FALLBACK"}
        by_code: dict[str, str] = {}
        for r in new_records:
            if r.get("code") and r.get("level") in (2, 4, 6):
                by_code[str(r["code"])] = r["id"]

        for r in new_records:
            code = str(r.get("code") or "")
            lvl = r.get("level")
            if lvl == 4 and len(code) == 4 and code[:2] in by_code:
                edges.append(_make_edge(by_code[code[:2]], "CONTAINS", r["id"], base_meta))
            elif lvl == 6 and len(code) == 6 and code[:4] in by_code:
                edges.append(_make_edge(by_code[code[:4]], "CONTAINS", r["id"], base_meta))
            elif lvl == 8 and len(code) == 8:
                hs4_id = by_code.get(code[:4])
                hs6_id = by_code.get(code[:6])
                if hs6_id:
                    edges.append(_make_edge(hs6_id, "CONTAINS", r["id"], base_meta))
                elif hs4_id:
                    derived_gid = f"hs:{doc_slug}:DERIVED_HS6_{code[:6]}"
                    if derived_gid not in nodes_by_id:
                        nodes_by_id[derived_gid] = {
                            "id": derived_gid,
                            "metadata": {
                                "type": "subheading",
                                "age_label": "Subheading",
                                "code": code[:6],
                                "code_compact": code[:6],
                                "level": 6,
                                "chapter": code[:2],
                                "heading": code[:4],
                                "virtual": True,
                                "navigation_only": True,
                                "document_key": doc_slug,
                                "staged_document_id": staged_doc_id,
                            },
                        }
                        edges.append(_make_edge(hs4_id, "CONTAINS", derived_gid, base_meta))
                    edges.append(_make_edge(derived_gid, "CONTAINS", r["id"], base_meta))
        return edges

    @classmethod
    def _build_legal_edges(
        cls,
        *,
        doc_slug: str,
        doc_meta: dict[str, Any],
        ast_by_id: dict[str, dict[str, Any]],
        node_to_graph_id: dict[str, str],
        nodes_by_id: dict[str, dict[str, Any]],
        new_records: list[dict[str, Any]],
        existing_nodes_for_refs: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Wire hierarchical CONTAINS and HS cross-references for non-HS legal/catalog docs."""
        edges: list[dict[str, Any]] = []
        base_meta = {"document_key": doc_slug, "basis": "LEGAL_AST_HIERARCHY"}

        # Ensure a LegalDocument root node exists for the document
        doc_root_gid = f"legal:{doc_slug}:DOC_ROOT"
        if doc_root_gid not in nodes_by_id:
            nodes_by_id[doc_root_gid] = {
                "id": doc_root_gid,
                "metadata": {
                    "type": "legal_document",
                    "age_label": "LegalDocument",
                    "code": doc_slug,
                    "label": doc_meta.get("document_no") or doc_meta.get("filename") or doc_slug,
                    "description": doc_meta.get("title") or doc_meta.get("document_no") or doc_slug,
                    "document_key": doc_slug,
                    "role": "scope",
                },
            }

        for nid, sn in ast_by_id.items():
            gid = node_to_graph_id.get(nid)
            if not gid or gid not in nodes_by_id or gid == doc_root_gid:
                continue
            parent_nid = sn.get("clean_parent_id")
            parent_gid = node_to_graph_id.get(parent_nid) if parent_nid else None
            if parent_gid and parent_gid in nodes_by_id and parent_gid != gid:
                edges.append(_make_edge(parent_gid, "CONTAINS", gid, base_meta))
            else:
                edges.append(_make_edge(doc_root_gid, "CONTAINS", gid, base_meta))

        # Attach any orphan record nodes (e.g. from v1 snapshots) to DOC_ROOT
        connected_targets = {e["target"] for e in edges}
        for rec in new_records:
            if rec["id"] != doc_root_gid and rec["id"] not in connected_targets:
                edges.append(_make_edge(doc_root_gid, "CONTAINS", rec["id"], base_meta))

        return edges

    @classmethod
    def verify_hs_hierarchy(
        cls,
        *,
        staged_chunks: list[dict[str, Any]],
        staged_nodes: list[dict[str, Any]] | None = None,
        document_meta: dict[str, Any] | None = None,
        combined_records: list[dict[str, Any]] | None = None,
        combined_nodes: list[dict[str, Any]] | None = None,
        combined_edges: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Validate staged HS structure via GraphContext.hs_hierarchy() and structural checks."""
        from rag.graph.context import GraphContext

        doc_meta = document_meta or {}
        staged_nodes = staged_nodes or []

        if combined_records is not None and combined_nodes is not None and combined_edges is not None:
            records_to_check = [
                r for r in staged_chunks
                if r.get("level") == 8 and r.get("role") == "candidate" and r.get("namespace") == "hs_classification"
            ]
            # Map clean staged chunk ids to combined_records
            rec_ids = {strip_doc_uuid_prefix(r.get("id")) for r in records_to_check}
            target_records = [r for r in combined_records if r["id"] in rec_ids]
            ctx = GraphContext(combined_records, combined_nodes, combined_edges)
            nodes_pool = combined_nodes
            edges_pool = combined_edges
            dataset_slug = target_records[0]["dataset"] if target_records else ""
        else:
            built = cls.build_records_and_graph(
                staged_chunks=staged_chunks,
                staged_nodes=staged_nodes,
                document_meta=doc_meta,
            )
            if not built["is_hs"]:
                return {
                    "valid": True,
                    "is_hs": False,
                    "total_hs8": 0,
                    "verified_hs8": 0,
                    "invalid_hs8": 0,
                    "invalid_items": [],
                    "nodes_count": len(built["nodes"]),
                    "edges_count": len(built["edges"]),
                }
            target_records = [
                r for r in built["records"]
                if r.get("level") == 8 and r.get("role") == "candidate"
            ]
            ctx = GraphContext(built["records"], built["nodes"], built["edges"])
            nodes_pool = built["nodes"]
            edges_pool = built["edges"]
            dataset_slug = built["dataset_slug"]

        invalid_items: list[dict[str, Any]] = []
        verified_count = 0

        # Check duplicate HS8 codes within the document
        code_counts: dict[str, int] = {}
        for rec in target_records:
            c = str(rec.get("code") or "")
            if c:
                code_counts[c] = code_counts.get(c, 0) + 1

        # Also validate code lengths on AST tariff nodes
        for sn in staged_nodes:
            nt = str(sn.get("node_type") or "")
            sc = sn.get("code")
            if nt in ("CHAPTER", "HEADING", "SUBHEADING", "AHTN_ENTRY") and sc:
                expected_len = {"CHAPTER": 2, "HEADING": 4, "SUBHEADING": 6, "AHTN_ENTRY": 8}[nt]
                if not str(sc).isdigit() or len(str(sc)) != expected_len:
                    invalid_items.append(
                        {
                            "chunk_id": None,
                            "node_id": strip_doc_uuid_prefix(sn.get("id")),
                            "code": str(sc),
                            "structure_status": "INVALID",
                            "legal_evidence_status": "INSUFFICIENT",
                            "errors": [f"{nt} code '{sc}' must be {expected_len} ASCII digits"],
                        }
                    )

        for rec in target_records:
            code = str(rec.get("code") or "")
            report = ctx.hs_hierarchy(rec, target_level=8)
            errs = list(report.get("errors") or [])
            if code and code_counts.get(code, 0) > 1:
                errs.append(f"Duplicate HS8 code '{code}' in document")

            if errs or report.get("status") != "VERIFIED":
                invalid_items.append(
                    {
                        "chunk_id": rec["id"],
                        "node_id": (rec.get("metadata") or {}).get("parent_node_id"),
                        "code": code,
                        "structure_status": report.get("structure_status", "INVALID"),
                        "legal_evidence_status": report.get("legal_evidence_status", "INSUFFICIENT"),
                        "errors": errs,
                    }
                )
            else:
                verified_count += 1

        return {
            "valid": len(invalid_items) == 0,
            "is_hs": True,
            "dataset_slug": dataset_slug,
            "total_hs8": len(target_records),
            "verified_hs8": verified_count,
            "invalid_hs8": len(invalid_items),
            "invalid_items": invalid_items,
            "nodes_count": len(nodes_pool),
            "edges_count": len(edges_pool),
        }
