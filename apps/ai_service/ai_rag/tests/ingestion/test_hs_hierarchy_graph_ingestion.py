"""Unit and integration tests for HS DOCX hierarchy extraction, Graph building, and Verification Gate."""

from pathlib import Path

import pytest

from rag.graph.context import GraphContext
from rag.ingestion.docx import DocType, NodeType, UnifiedDOCXParser
from rag.ingestion.docx.hs_parser import HSParser
from rag.ingestion.jobs.hs_graph_builder import HSGraphBuilder

CHAPTER_91_DEMO = Path.home() / "Downloads/TT31_Chuong_91_Dong_Ho_Demo.docx"


def test_hs_parser_dash_depth_tt31_weights():
    assert HSParser._dash_depth("- Đồng hồ đeo tay") == (1, "Đồng hồ đeo tay")
    assert HSParser._dash_depth("-- Chỉ có mặt hiển thị") == (2, "Chỉ có mặt hiển thị")
    assert HSParser._dash_depth("- - Hoạt động bằng điện:") == (2, "Hoạt động bằng điện:")
    assert HSParser._dash_depth("– Loại khác") == (2, "Loại khác")
    assert HSParser._dash_depth("— Loại khác") == (3, "Loại khác")
    assert HSParser._dash_depth("---- Đồng hồ hàng hải") == (4, "Đồng hồ hàng hải")
    assert HSParser._dash_depth("Không có dấu gạch") == (0, "Không có dấu gạch")


def _parsed_to_staged_dicts(parsed) -> tuple[dict, list[dict], list[dict]]:
    doc_meta = {
        "id": parsed.metadata["document_id"],
        "filename": parsed.filename,
        "file_sha256": parsed.file_sha256,
        "document_type": parsed.document_type.value,
        "document_no": parsed.document_no,
        "title": parsed.title,
    }
    staged_nodes = [
        {
            "id": n.id,
            "parent_node_id": n.parent_id,
            "node_type": n.node_type.value,
            "node_level": n.node_level,
            "node_order": n.node_order,
            "canonical_anchor": n.canonical_anchor,
            "code": n.code,
            "title": n.title,
            "source_text": n.source_text,
            "source_location": n.source_location.to_dict(),
            "breadcrumb": n.breadcrumb,
            "metadata": n.metadata,
        }
        for n in parsed.nodes
    ]
    staged_chunks = [
        {
            "id": c.chunk_id,
            "node_id": c.node_id,
            "chunk_type": c.chunk_type.value,
            "code": c.code,
            "level": c.level,
            "role": c.role,
            "namespace": c.namespace,
            "source_text": c.source_text,
            "embedding_text": c.embedding_text,
            "breadcrumb": c.breadcrumb,
            "source_location": c.source_location.to_dict(),
            "metadata": c.metadata,
        }
        for c in parsed.chunks
    ]
    return doc_meta, staged_nodes, staged_chunks


@pytest.mark.skipif(not CHAPTER_91_DEMO.is_file(), reason="Demo DOCX not present in ~/Downloads")
def test_parse_and_verify_chapter_91_demo_graph():
    parsed = UnifiedDOCXParser.parse_file(CHAPTER_91_DEMO)
    assert parsed.document_type == DocType.HS_NOMENCLATURE
    assert parsed.document_no == "31/2022/TT-BTC"

    by_type = {}
    for n in parsed.nodes:
        by_type.setdefault(n.node_type, []).append(n)

    assert len(by_type[NodeType.PART]) == 1
    assert by_type[NodeType.PART][0].code == "XVIII"
    assert len(by_type[NodeType.CHAPTER]) == 1
    assert by_type[NodeType.CHAPTER][0].code == "91"
    assert len(by_type[NodeType.CHAPTER_NOTE]) == 4
    assert len(by_type[NodeType.HEADING]) == 2
    assert len(by_type[NodeType.BRANCH_CONTEXT]) == 6
    assert len(by_type[NodeType.AHTN_ENTRY]) == 13
    assert all(c.parent_node_id is not None for c in parsed.chunks)
    assert all(c.role != "boilerplate" for c in parsed.chunks)

    doc_meta, staged_nodes, staged_chunks = _parsed_to_staged_dicts(parsed)
    built = HSGraphBuilder.build_records_and_graph(
        staged_chunks=staged_chunks,
        staged_nodes=staged_nodes,
        document_meta=doc_meta,
    )

    assert built["is_hs"] is True
    assert built["dataset_slug"] == "tt31_2022"
    rels = {}
    for e in built["edges"]:
        rels[e["relation"]] = rels.get(e["relation"], 0) + 1
    assert rels.get("CONTAINS", 0) >= 29
    assert rels.get("CONTEXT_FOR", 0) == 13
    assert rels.get("HAS_LEGAL_NOTE", 0) == 4
    assert rels.get("CONSTRAINED_BY", 0) >= 60

    ctx = GraphContext(built["records"], built["nodes"], built["edges"])
    hs8_rows = [r for r in built["records"] if r["level"] == 8 and r["role"] == "candidate"]
    assert len(hs8_rows) == 13
    for row in hs8_rows:
        res = ctx.hs_hierarchy(row)
        assert res["status"] == "VERIFIED", f"{row['code']} failed: {res}"
        assert res["structure_status"] == "VERIFIED"
        assert res["legal_evidence_status"] == "VERIFIED"

    sample_91011100 = next(r for r in hs8_rows if r["code"] == "91011100")
    sv = ctx.source_view(sample_91011100)
    assert len(sv["context_ids"]) == 1
    assert len(sv["note_ids"]) == 4
    ctx_texts = [c["text"] for c in sv["citations"] if c["id"] in sv["context_ids"]]
    assert any("hoạt động bằng điện" in t for t in ctx_texts)

    gate_report = HSGraphBuilder.verify_hs_hierarchy(
        staged_chunks=staged_chunks,
        staged_nodes=staged_nodes,
        document_meta=doc_meta,
    )
    assert gate_report["valid"] is True
    assert gate_report["verified_hs8"] == 13
    assert gate_report["invalid_hs8"] == 0


def test_verification_gate_rejects_broken_hs_hierarchy():
    doc_meta = {
        "id": "broken-doc",
        "filename": "broken.docx",
        "file_sha256": "a" * 64,
        "document_type": "HS_NOMENCLATURE",
        "document_no": "99/2026/TT-BTC",
    }
    # Case 1: 91021100 placed under heading 9101 (branch mismatch)
    # Case 2: 91031000 placed directly under chapter 91 (missing HS4 heading)
    staged_nodes = [
        {"id": "chap_91", "parent_node_id": None, "node_type": "CHAPTER", "node_level": 2, "node_order": 1, "code": "91", "title": "Chương 91", "source_text": "Chương 91", "breadcrumb": "Chương 91", "metadata": {"chapter": "91"}},
        {"id": "heading_9101", "parent_node_id": "chap_91", "node_type": "HEADING", "node_level": 4, "node_order": 2, "code": "9101", "title": "Nhóm 9101", "source_text": "91.01 Đồng hồ", "breadcrumb": "Chương 91 > Nhóm 9101", "metadata": {"chapter": "91", "heading": "9101"}},
        {"id": "ahtn_91021100", "parent_node_id": "heading_9101", "node_type": "AHTN_ENTRY", "node_level": 8, "node_order": 3, "code": "91021100", "title": "Sai nhánh", "source_text": "9102.11.00 Sai nhánh", "breadcrumb": "Chương 91 > Nhóm 9101 > 91021100", "metadata": {"chapter": "91", "heading": "9102", "hs6": "910211", "ahtn8": "91021100"}},
        {"id": "ahtn_91031000", "parent_node_id": "chap_91", "node_type": "AHTN_ENTRY", "node_level": 8, "node_order": 4, "code": "91031000", "title": "Thiếu HS4", "source_text": "9103.10.00 Thiếu HS4", "breadcrumb": "Chương 91 > 91031000", "metadata": {"chapter": "91", "heading": "9103", "hs6": "910310", "ahtn8": "91031000"}},
    ]
    staged_chunks = [
        {"id": "hs:tt99_2026:chap_91", "node_id": "chap_91", "chunk_type": "tariff_entry", "code": "91", "level": 2, "role": "scope", "namespace": "hs_classification", "source_text": "Chương 91", "embedding_text": "Chương 91", "breadcrumb": "Chương 91", "source_location": {}, "metadata": {"document_no": "99/2026/TT-BTC", "node_type": "CHAPTER", "chapter": "91"}},
        {"id": "hs:tt99_2026:hs4_9101", "node_id": "heading_9101", "chunk_type": "tariff_entry", "code": "9101", "level": 4, "role": "candidate", "namespace": "hs_classification", "source_text": "91.01 Đồng hồ", "embedding_text": "91.01 Đồng hồ", "breadcrumb": "Chương 91 > Nhóm 9101", "source_location": {}, "metadata": {"document_no": "99/2026/TT-BTC", "node_type": "HEADING", "chapter": "91", "heading": "9101"}},
        {"id": "hs:tt99_2026:hs8_91021100", "node_id": "ahtn_91021100", "chunk_type": "tariff_entry", "code": "91021100", "level": 8, "role": "candidate", "namespace": "hs_classification", "source_text": "9102.11.00 Sai nhánh", "embedding_text": "9102.11.00 Sai nhánh", "breadcrumb": "Chương 91 > Nhóm 9101 > 91021100", "source_location": {}, "metadata": {"document_no": "99/2026/TT-BTC", "node_type": "AHTN_ENTRY", "chapter": "91", "heading": "9102"}},
        {"id": "hs:tt99_2026:hs8_91031000", "node_id": "ahtn_91031000", "chunk_type": "tariff_entry", "code": "91031000", "level": 8, "role": "candidate", "namespace": "hs_classification", "source_text": "9103.10.00 Thiếu HS4", "embedding_text": "9103.10.00 Thiếu HS4", "breadcrumb": "Chương 91 > 91031000", "source_location": {}, "metadata": {"document_no": "99/2026/TT-BTC", "node_type": "AHTN_ENTRY", "chapter": "91", "heading": "9103"}},
    ]

    report = HSGraphBuilder.verify_hs_hierarchy(
        staged_chunks=staged_chunks,
        staged_nodes=staged_nodes,
        document_meta=doc_meta,
    )
    assert report["valid"] is False
    assert report["invalid_hs8"] == 2
    bad_codes = {item["code"] for item in report["invalid_items"]}
    assert bad_codes == {"91021100", "91031000"}
