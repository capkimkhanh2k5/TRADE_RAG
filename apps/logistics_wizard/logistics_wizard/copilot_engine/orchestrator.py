"""4-Branch Agentic Copilot Orchestrator (Quyet-1.0-Small + MariaDB Memory + DeepRAG + Realtime WebSocket)."""

from __future__ import annotations

import concurrent.futures
import html
import json
import logging
import os
import re
import time
import uuid
from typing import Any, Dict, List, Optional
from urllib.parse import quote

import frappe
import requests

from .agent_client import compare_hs_candidates, synthesize_chat
from .analytics_executor import is_multi_case_analytics_query, run_nlq_query
from .erp_tools import collect_erp_context, resolve_case_id_from_query
from .specialist_dispatch import (
    SPECIALIST_LABELS_VI,
    dispatch_multi_specialists,
    dispatch_specialist_agent,
    finalize_specialist_results,
    prepare_specialist_jobs,
    render_multi_specialist_fallback_html,
    select_specialist_agent,
    select_specialist_agents,
    should_override_hybrid_for_specialist,
)
from .llm_client import markdown_to_safe_html
from .router_client import route_query
from .session_store import (
    create_new_session,
    get_or_create_session,
    get_sliding_window,
    get_working_state,
    save_turn,
)

logger = logging.getLogger("logistics_wizard.copilot.orchestrator")

AI_RAG_SERVICE_URL = (os.getenv("AI_RAG_SERVICE_URL") or "http://ai-rag-service:8001").rstrip("/")

ROUTE_LABELS_VI = {
    "DIRECT_CHAT": "Hội thoại trực tiếp",
    "ERP_DATA": "Dữ liệu ERPNext (MariaDB)",
    "DEEP_RAG": "DeepRAG Pháp lý & Mã HS",
    "HYBRID_ERP_RAG": "Liên miền ERPNext + DeepRAG",
}


def _emit_progress(
    request_id: str,
    step: str,
    stage: str,
    case_id: Optional[str],
    user: str,
    route: Optional[str] = None,
) -> None:
    """Push live thinking step over Frappe Socket.IO and mirror into Redis for polling fallback."""
    payload = {
        "request_id": request_id,
        "step": step,
        "stage": stage,
        "route": route,
        "case_id": case_id,
    }
    try:
        cache_key = f"copilot_progress:{request_id}"
        existing = frappe.cache.get_value(cache_key) or []
        if not isinstance(existing, list):
            existing = []
        existing.append({"step": step, "stage": stage, "route": route})
        frappe.cache.set_value(cache_key, existing[-20:], expires_in_sec=300)
    except Exception:
        pass
    try:
        frappe.publish_realtime(
            event="copilot_progress",
            message=payload,
            user=user,
        )
    except Exception:
        pass


def _map_deep_rag_stage(step_msg: str) -> str:
    """Map DeepRAG stream step text to a structured progress stage."""
    lower = step_msg.lower()
    if "proof contract" in lower or "tổng hợp" in lower:
        return "synthesis"
    if "cascade" in lower or "rerank" in lower or "đóng gói" in lower or "đồ thị" in lower:
        return "rag_rerank"
    return "rag_retrieve"


def _call_deep_rag_stream(
    *,
    query: str,
    supplements: List[str],
    erp_context: Optional[str],
    request_id: str,
    case_id: Optional[str],
    user: str,
    thinking_steps: List[str],
    route: str = "DEEP_RAG",
) -> Dict[str, Any]:
    """Stream progress from ai-rag-service /deep-rag-stream and forward events via WebSocket."""
    payload: Dict[str, Any] = {
        "query": query,
        "supplements": supplements,
        "erp_context": erp_context,
        "legal_only": route == "HYBRID_ERP_RAG",
        "use_cache": True,
    }
    try:
        with requests.post(
            f"{AI_RAG_SERVICE_URL}/deep-rag-stream",
            json=payload,
            stream=True,
            timeout=(10, 570),
        ) as resp:
            resp.raise_for_status()
            final_data: Optional[Dict[str, Any]] = None
            for raw_line in resp.iter_lines(decode_unicode=True):
                if not raw_line:
                    continue
                try:
                    evt = json.loads(raw_line)
                except Exception:
                    continue
                etype = evt.get("type")
                if etype == "progress" and evt.get("step"):
                    step_msg = str(evt["step"])
                    thinking_steps.append(step_msg)
                    _emit_progress(request_id, step_msg, _map_deep_rag_stage(step_msg), case_id, user, route=route)
                elif etype == "result":
                    final_data = evt.get("data")
                elif etype == "error":
                    return {"success": False, "error": evt.get("error", "DeepRAG stream error")}
            if final_data:
                return final_data
            return {"success": False, "error": "DeepRAG stream ended without result"}
    except Exception as exc:
        logger.warning("ai-rag-service stream call failed (%s); falling back to ai_hs_advisor.", exc)
        return {"success": False, "error": str(exc)}


_TITLE_PDF_RE = re.compile(r"([A-Za-z0-9._\-\s]+\.pdf)", re.IGNORECASE)
_TITLE_PAGE_RE = re.compile(r"trang\s+PDF\s+(\d+)", re.IGNORECASE)
_INLINE_CITE_RUN_RE = re.compile(r"(?:\s*\[S\d+\])+")
_SINGLE_CITE_RE = re.compile(r"\[(S\d+)\]")


def _build_pdf_url(document: str, page: Optional[int] = None) -> str:
    doc = str(document or "").strip()
    if not doc or not doc.lower().endswith(".pdf"):
        return ""
    base_url = f"/api/method/logistics_wizard.api.get_rag_source_pdf?doc={quote(doc)}"
    if page is not None and str(page).isdigit() and int(page) > 0:
        return f"{base_url}#page={int(page)}"
    return base_url


def _enrich_rag_sources(raw_sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Attach PDF deep-link URLs and deduplicate sources sharing the same (document, page)."""
    grouped: Dict[str, Dict[str, Any]] = {}
    order: List[str] = []

    for src in raw_sources or []:
        if not isinstance(src, dict):
            continue
        title = str(src.get("title") or "").strip()
        doc_name = str(src.get("document") or "").strip()
        if not doc_name and title:
            m_doc = _TITLE_PDF_RE.search(title)
            if m_doc:
                doc_name = m_doc.group(1).strip()
        page = src.get("page")
        pages = [int(p) for p in (src.get("pages") or []) if str(p).isdigit()]
        if page is None and pages:
            page = pages[0]
        if page is None and title:
            m_pg = _TITLE_PAGE_RE.search(title)
            if m_pg:
                page = int(m_pg.group(1))
        if page is not None and str(page).isdigit():
            page = int(page)
            if page not in pages:
                pages.insert(0, page)
        else:
            page = None

        labels = list(src.get("labels") or ([] if not src.get("label") else [str(src.get("label"))]))
        excerpts = list(src.get("excerpts") or [])
        if not excerpts and (src.get("snippet") or src.get("label")):
            excerpts = [
                {
                    "id": str(src.get("id") or ""),
                    "label": str(src.get("label") or ""),
                    "code": str(src.get("code") or ""),
                    "snippet": str(src.get("snippet") or ""),
                    "pages": pages,
                }
            ]

        pdf_url = _build_pdf_url(doc_name, page)
        key = f"{doc_name}::p{page}" if doc_name else (title or str(src.get("id") or len(order)))
        if key not in grouped:
            order.append(key)
            clean_title = (
                f"{doc_name} · Trang {page}"
                if doc_name and page is not None
                else (doc_name or title or "Nguồn pháp lý")
            )
            grouped[key] = {
                "id": str(src.get("id") or ""),
                "label": labels[0] if labels else str(src.get("label") or ""),
                "labels": labels,
                "document": doc_name,
                "page": page,
                "pages": pages,
                "title": clean_title,
                "raw_title": title,
                "snippet": str(src.get("snippet") or (excerpts[0]["snippet"] if excerpts else "")),
                "excerpts": excerpts,
                "chunk_count": max(1, len(excerpts)),
                "pdf_url": pdf_url,
            }
        else:
            entry = grouped[key]
            for lb in labels:
                if lb and lb not in entry["labels"]:
                    entry["labels"].append(lb)
            for p in pages:
                if p not in entry["pages"]:
                    entry["pages"].append(p)
            existing_ids = {(e.get("label"), e.get("snippet")) for e in entry["excerpts"]}
            for ex in excerpts:
                sig = (ex.get("label"), ex.get("snippet"))
                if sig not in existing_ids:
                    entry["excerpts"].append(ex)
                    existing_ids.add(sig)
            entry["chunk_count"] = max(1, len(entry["excerpts"]))
            if not entry["pdf_url"] and pdf_url:
                entry["pdf_url"] = pdf_url

    return [grouped[k] for k in order]


def _additional_items(answer: str, items: List[str]) -> List[str]:
    """Mirror cli.py deduplication so questions already printed in answer_text are not repeated."""
    normalized = " ".join((answer or "").casefold().split())
    out: List[str] = []
    seen = set()
    for item in items or []:
        text = str(item or "").strip()
        if not text:
            continue
        key = " ".join(text.casefold().split()).rstrip(".?!;:")
        if key in seen or key in normalized:
            continue
        seen.add(key)
        out.append(text)
    return out


def _suggest_quick_replies(missing_info: List[str]) -> List[str]:
    """Generate contextual 1-click follow-up chips for common HS clarification questions."""
    joined = " ".join(str(m or "").lower() for m in (missing_info or []))
    chips: List[str] = []
    if any(k in joined for k in ["nguyên chiếc", "khung gầm", "cabin", "ckd", "skd", "tháo rời"]):
        chips.extend(["Xe nguyên chiếc hoàn chỉnh (CBU)", "Dạng tháo rời / khung gầm lắp động cơ"])
    if any(k in joined for k in ["số chỗ", "chở người", "10 người"]):
        chips.extend(["Xe 7 chỗ (dưới 10 người kể cả lái xe)", "Xe từ 10 chỗ trở lên"])
    if any(k in joined for k in ["động cơ", "điện", "nhiên liệu", "xi-lanh", "dung tích"]):
        chips.extend(["Chạy thuần điện (chỉ dùng động cơ điện)", "Động cơ xăng / Hybrid"])
    if any(k in joined for k in ["mới", "đã qua sử dụng", "tình trạng"]):
        chips.extend(["Hàng mới 100%", "Đã qua sử dụng"])
    return list(dict.fromkeys(chips))[:4]


def _linkify_inline_citations(rendered_html: str, enriched_sources: List[Dict[str, Any]]) -> str:
    """Turn raw `[S17] [S22] ...` citation walls into compact, clickable PDF page badges."""
    label_meta: Dict[str, Dict[str, Any]] = {}
    for s in enriched_sources:
        for lb in s.get("labels") or ([s.get("label")] if s.get("label") else []):
            if lb and lb not in label_meta:
                label_meta[lb] = s

    def _replace_run(match: re.Match) -> str:
        labels = _SINGLE_CITE_RE.findall(match.group(0))
        if not labels:
            return match.group(0)
        badges: List[str] = []
        shown = labels[:3]
        for lb in shown:
            meta = label_meta.get(lb)
            if meta and meta.get("pdf_url"):
                tip = html.escape(f"{meta.get('title') or lb} — Mở PDF đúng trang")
                href = html.escape(meta["pdf_url"])
                badges.append(
                    f'<a class="lw-inline-cite" href="{href}" target="_blank" rel="noopener" '
                    f'data-cite="{html.escape(lb)}" title="{tip}">{html.escape(lb)}</a>'
                )
            else:
                badges.append(f'<span class="lw-inline-cite" data-cite="{html.escape(lb)}">{html.escape(lb)}</span>')
        if len(labels) > 3:
            extra = len(labels) - 3
            all_list = html.escape(", ".join(labels))
            badges.append(
                f'<span class="lw-inline-cite lw-inline-cite-more" data-action="expand-sources" '
                f'title="Tổng {len(labels)} trích dẫn: {all_list}">+{extra} nguồn</span>'
            )
        return " " + "".join(badges)

    return _INLINE_CITE_RUN_RE.sub(_replace_run, rendered_html)


def _hs_digits_only(code: Any) -> str:
    return "".join(ch for ch in str(code or "") if ch.isdigit())


def _format_hs8_code(code: Any) -> str:
    d = _hs_digits_only(code)
    if len(d) == 8:
        return f"{d[:4]}.{d[4:6]}.{d[6:8]}"
    if len(d) == 6:
        return f"{d[:4]}.{d[4:6]}"
    if len(d) == 4:
        return f"{d[:2]}.{d[2:4]}"
    return str(code or "").strip()


def _sanitize_unmatched_text(text: str) -> str:
    """Strip operational/HR disclaimers out of 'unmatched' — 'Chưa khớp' must ONLY describe factual tariff mismatches."""
    t = " ".join(str(text or "").split()).strip()
    if not t:
        return ""
    lower = t.lower()
    non_mismatch_markers = (
        "cán bộ xnk",
        "đối chiếu chứng từ",
        "xác nhận trước khi khai báo",
        "chưa có yếu tố chưa khớp",
        "không có điểm chưa khớp",
        "không phát hiện điểm chưa khớp",
        "không có yếu tố nào chưa khớp",
        "không có điểm nào chưa khớp",
        "không có mâu thuẫn",
        "không có sai khác",
    )
    if any(m in lower for m in non_mismatch_markers):
        return ""
    return t


def _select_hs_comparison_candidates(
    hs8_cands: List[Dict[str, Any]],
    recommended_hs_digits: str,
    *,
    max_related: int = 3,
) -> List[Dict[str, Any]]:
    """Select 1 recommended HS code (when available) plus up to `max_related` unique 8-digit HS candidates."""
    selected: List[Dict[str, Any]] = []
    seen: set[str] = set()
    has_rec = False

    if len(recommended_hs_digits) == 8:
        for cand in hs8_cands:
            digits = _hs_digits_only(cand.get("hs_code"))
            if digits == recommended_hs_digits and digits not in seen:
                selected.append(cand)
                seen.add(digits)
                has_rec = True
                break

    target_total = (1 + max_related) if has_rec else max_related
    for cand in hs8_cands:
        digits = _hs_digits_only(cand.get("hs_code"))
        if not digits or digits in seen:
            continue
        selected.append(cand)
        seen.add(digits)
        if len(selected) >= target_total:
            break
    return selected


def _compare_hs_candidates(
    *,
    query: str,
    supplements: List[str],
    answer_text: str,
    candidates: List[Dict[str, Any]],
    recommended_hs: Optional[str],
) -> Dict[str, Dict[str, str]]:
    """Use fast LLM (gemini-3.5-flash-lite) to compare strictly 8-digit leaf HS codes using full hierarchy, branch_context, and sibling exclusions."""
    if not candidates:
        return {}
    full_desc = " | ".join([query, *(supplements or [])]).strip()
    cand_input = [
        {
            "hs_code_8": _hs_digits_only(c.get("hs_code")),
            "hs_code_formatted": c.get("hs_code_formatted") or _format_hs8_code(c.get("hs_code")),
            "chapter": c.get("chapter"),
            "heading": c.get("heading"),
            "heading_text": c.get("heading_text") or "",
            "subheading_text": c.get("subheading_text") or "",
            "branch_context": c.get("branch_context") or "",
            "is_residual": bool(c.get("is_residual")),
            "other_branch_contexts": list(c.get("other_branch_contexts") or []),
            "sibling_total_count": int(c.get("sibling_total_count") or len(c.get("sibling_specific_codes") or [])),
            "sibling_specific_codes": list(c.get("sibling_specific_codes") or [])[:5],
            "breadcrumb": c.get("breadcrumb") or "",
            "leaf_description": c.get("description") or "",
        }
        for c in candidates
    ]
    try:
        res = compare_hs_candidates(
            product_query=full_desc,
            recommended_hs_code=_hs_digits_only(recommended_hs),
            legal_summary=(answer_text or "")[:1200],
            candidates_8_digit=cand_input,
        )
        if res.get("ok") and isinstance(res.get("items"), dict):
            return res["items"]
    except Exception as exc:
        logger.debug("HS candidates comparison skipped: %s", exc)
    return {}


def _compare_top3_hs_candidates(
    *,
    query: str,
    supplements: List[str],
    answer_text: str,
    top3: List[Dict[str, Any]],
    recommended_hs: Optional[str],
) -> Dict[str, Dict[str, str]]:
    """Backward-compatible wrapper for `_compare_hs_candidates`."""
    return _compare_hs_candidates(
        query=query,
        supplements=supplements,
        answer_text=answer_text,
        candidates=top3,
        recommended_hs=recommended_hs,
    )


def _format_deep_rag_html(
    rag_res: Dict[str, Any],
    enriched_sources: Optional[List[Dict[str, Any]]] = None,
    *,
    query: str = "",
    supplements: Optional[List[str]] = None,
) -> str:
    """Format validated DeepRAG answer: hide HS cards while MISSING_PRODUCT_INFO; otherwise show 1 recommended + up to 3 related 8-digit HS codes with matched/unmatched comparison."""
    parts: List[str] = []
    status = str(rag_res.get("status") or "")
    raw_hs_code = rag_res.get("recommended_hs_code")
    requested_levels = rag_res.get("classification_levels") or []
    hs_digits = _hs_digits_only(raw_hs_code)
    hs_formatted = _format_hs8_code(hs_digits) if len(hs_digits) in {4, 6, 8} else ""
    hs_banner_labels = {
        8: "Mã HS 8 chữ số đề xuất tham khảo:",
        6: "Phân nhóm HS 6 chữ số đề xuất tham khảo:",
        4: "Nhóm HS 4 chữ số đề xuất tham khảo:",
    }
    answer_text = str(rag_res.get("answer_text") or "").strip()
    sources_list = enriched_sources if enriched_sources is not None else _enrich_rag_sources(rag_res.get("sources") or [])

    if status == "RECOMMENDATION" and hs_formatted:
        banner_label = hs_banner_labels.get(len(hs_digits), "Mã HS đề xuất tham khảo:")
        parts.append(
            f'<div class="lw-rag-banner lw-rag-banner-ok">'
            f'<span class="lw-rag-banner-icon" aria-hidden="true">'
            f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>'
            f'</span>'
            f'<div><strong>{html.escape(banner_label)}</strong> <code class="lw-hs-code-hero">{html.escape(hs_formatted)}</code>'
            f'<div class="lw-rag-banner-sub">Đã kiểm chứng Proof Contract · Cần cán bộ XNK xác nhận trước khi khai báo.</div></div>'
            f'</div>'
        )
    elif status == "MISSING_PRODUCT_INFO":
        parts.append(
            '<div class="lw-rag-banner lw-rag-banner-warn">'
            '<span class="lw-rag-banner-icon" aria-hidden="true">'
            '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>'
            '</span>'
            '<div><strong>Cần bổ sung thêm thông số để phân loại hàng hóa</strong>'
            '<div class="lw-rag-banner-sub">Vui lòng trả lời câu hỏi ở ô bổ sung phía dưới.</div></div>'
            '</div>'
        )

    if answer_text:
        rendered = markdown_to_safe_html(answer_text)
        parts.append(_linkify_inline_citations(rendered, sources_list))

    missing_legal = _additional_items(answer_text, rag_res.get("missing_legal_evidence") or [])
    if missing_legal:
        items_html = "".join(f"<li>{html.escape(str(m))}</li>" for m in missing_legal)
        parts.append(f"<p><strong>Lưu ý phạm vi căn cứ pháp lý:</strong></p><ul>{items_html}</ul>")

    # ONLY show 1 recommended + up to 3 related strictly 8-digit leaf HS comparison cards AFTER product info is sufficient!
    raw_cands = list(rag_res.get("hs_candidates") or [])
    hs8_cands = [c for c in raw_cands if len(_hs_digits_only(c.get("hs_code"))) == 8]
    if (
        hs8_cands
        and status not in {"ANSWERED", "MISSING_PRODUCT_INFO"}
        and len(hs_digits) not in {4, 6}
        and (not requested_levels or 8 in requested_levels)
    ):
        selected_cands = _select_hs_comparison_candidates(hs8_cands, hs_digits, max_related=3)
        has_rec_in_selected = bool(
            len(hs_digits) == 8 and any(_hs_digits_only(c.get("hs_code")) == hs_digits for c in selected_cands)
        )

        comp_map = _compare_hs_candidates(
            query=query,
            supplements=supplements or [],
            answer_text=answer_text,
            candidates=selected_cands,
            recommended_hs=hs_digits,
        )

        card_items: List[str] = []
        for idx, c in enumerate(selected_cands):
            digits = _hs_digits_only(c.get("hs_code"))
            formatted = str(c.get("hs_code_formatted") or _format_hs8_code(digits))
            chapter = str(c.get("chapter") or digits[:2])
            heading4 = f"{digits[:2]}.{digits[2:4]}"
            sub6 = f"{digits[:4]}.{digits[4:6]}"
            branch_ctx = str(c.get("branch_context") or "").strip()
            desc = str(c.get("description") or "").strip()
            bc = str(c.get("breadcrumb") or "").strip()
            if not bc or formatted not in bc:
                bc_parts = [f"Chương {chapter}", f"Nhóm {heading4}", f"Phân nhóm {sub6}"]
                if branch_ctx:
                    bc_parts.append(f"Nhánh: {branch_ctx}")
                bc_parts.append(f"Mã HS {formatted}")
                bc = " → ".join(bc_parts)
            cand_pdf = _build_pdf_url(c.get("document") or "", c.get("page"))

            cmp = comp_map.get(digits) or {}
            is_best = bool(len(hs_digits) == 8 and digits == hs_digits) or (cmp.get("verdict") == "Phù hợp nhất")
            verdict = cmp.get("verdict") or ("Phù hợp nhất" if is_best else "Cần kiểm tra thêm")
            verdict_cls = "verdict-best" if verdict == "Phù hợp nhất" else ("verdict-no" if "chưa" in verdict.lower() or "không" in verdict.lower() else "verdict-check")
            matched_txt = cmp.get("matched") or (
                "Phù hợp mô tả nhóm hàng, nhánh biểu thuế và các tiêu chí phân loại đã xác nhận." if is_best else "Thuộc cùng nhóm/phân nhóm liên quan trong Biểu thuế."
            )
            exclusion_txt = str(cmp.get("exclusion_reason") or "").strip()
            unmatched_txt = _sanitize_unmatched_text(cmp.get("unmatched") or "")
            if not unmatched_txt and not is_best:
                unmatched_txt = "Chưa khớp điều kiện nhánh biểu thuế hoặc thông số hàng hóa so với mã đề xuất."

            branch_pill = (
                f'<div class="lw-hs-branch-pill">Nhánh biểu thuế: <strong>{html.escape(branch_ctx)}</strong></div>'
                if branch_ctx
                else ""
            )
            exclusion_row = (
                f'<div class="lw-hs-exclude-row"><span class="lw-exclude-tag">↪ Lý do thuộc "Loại khác":</span> <span>{html.escape(exclusion_txt)}</span></div>'
                if exclusion_txt
                else ""
            )
            unmatched_row = (
                f'<div class="lw-hs-unmatch-row"><span class="lw-unmatch-tag">✗ Chưa khớp:</span> <span>{html.escape(unmatched_txt)}</span></div>'
                if unmatched_txt
                else ""
            )

            pdf_btn = (
                f'<a class="lw-hs-card-link" href="{html.escape(cand_pdf)}" target="_blank" rel="noopener">'
                f'<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>'
                f' PDF trang {int(c["page"])} ↗</a>'
                if cand_pdf and c.get("page")
                else ""
            )
            graph_btn = (
                f'<button type="button" class="lw-hs-card-link lw-btn-open-graph" data-chapter="{html.escape(chapter)}" data-code="{html.escape(digits)}">'
                f'<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"></circle><circle cx="6" cy="12" r="3"></circle><circle cx="18" cy="19" r="3"></circle><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"></line><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"></line></svg>'
                f' Đồ thị Chương {html.escape(chapter)}</button>'
            )
            card_items.append(
                f'<div class="lw-hs-card lw-hs-compare-card{" is-best" if is_best else ""}">'
                f'<div class="lw-hs-card-head">'
                f'<div class="lw-hs-card-toprow">'
                f'<code class="lw-hs-card-code">#{idx + 1} · {html.escape(formatted)}</code>'
                f'<span class="lw-hs-verdict {verdict_cls}">{html.escape(verdict)}</span>'
                f'</div>'
                f'<span class="lw-hs-card-path">{html.escape(bc)}</span>'
                f'</div>'
                f'{branch_pill}'
                f'<div class="lw-hs-card-desc">{html.escape(desc)}</div>'
                f'<div class="lw-hs-compare-rows">'
                f'<div class="lw-hs-match-row"><span class="lw-match-tag">✓ Khớp:</span> <span>{html.escape(matched_txt)}</span></div>'
                f'{exclusion_row}'
                f'{unmatched_row}'
                f'</div>'
                f'<div class="lw-hs-card-actions">{pdf_btn}{graph_btn}</div>'
                f'</div>'
            )
        section_title = (
            f"Đối chiếu mã đề xuất & Top {len(selected_cands) - 1} mã HS 8 chữ số liên quan (Khớp / Chưa khớp)"
            if has_rec_in_selected and len(selected_cands) > 1
            else f"Đối chiếu Top {len(selected_cands)} mã HS 8 chữ số (Khớp / Chưa khớp)"
        )
        parts.append(
            f'<div class="lw-hs-section">'
            f'<div class="lw-hs-section-title">'
            f'<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0284c7" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>'
            f' {html.escape(section_title)}</div>'
            f'<div class="lw-hs-compare-list">{"".join(card_items)}</div>'
            f'</div>'
        )

    return "".join(parts) or "<p>Không có nội dung phản hồi từ DeepRAG.</p>"


def _render_erp_fallback_html(facts: Dict[str, Any]) -> str:
    """Deterministic HTML fallback if external LLM synthesis is temporarily unreachable."""
    cid = html.escape(str(facts.get("case_id") or "N/A"))
    party = html.escape(str(facts.get("party") or "N/A"))
    lines = [
        f"<p>Thông tin trực tiếp từ <strong>MariaDB ERPNext</strong> cho hồ sơ <strong>{cid}</strong> ({party}):</p><ul>",
        f"<li><strong>Nghiệp vụ & Tuyến:</strong> {html.escape(str(facts.get('trade_type') or ''))} — "
        f"{html.escape(str(facts.get('origin_port') or 'N/A'))} &rarr; {html.escape(str(facts.get('destination_port') or 'N/A'))} "
        f"(Giai đoạn: <code>{html.escape(str(facts.get('current_stage') or 'N/A'))}</code>).</li>",
    ]
    if "costing" in facts:
        c = facts["costing"]
        lines.append(
            f"<li><strong>Chi phí Landed Cost:</strong> Thực tế <code>{c['actual_cost']:,.2f}</code> vs Dự toán "
            f"<code>{c['estimated_cost']:,.2f}</code> (Chênh lệch: <strong>{c['variance_amount']:+,.2f} / {c['variance_pct']:+.1f}%</strong>, LCV: <code>{html.escape(str(c['lcv_id']))}</code>).</li>"
        )
    if "tracking" in facts and (facts["tracking"].get("shipment") or {}):
        s = facts["tracking"]["shipment"]
        lines.append(
            f"<li><strong>Vận đơn & Hành trình:</strong> <code>{html.escape(str(s.get('tracking_number') or 'N/A'))}</code> "
            f"({html.escape(str(s.get('carrier') or 'N/A'))}) — Trạng thái: <strong>{html.escape(str(s.get('status') or 'N/A'))}</strong>, "
            f"ETA: <strong>{html.escape(str(s.get('eta') or 'N/A'))}</strong>, Delay: {s.get('delay_days', 0)} ngày.</li>"
        )
    if "docs_customs" in facts:
        dc = facts["docs_customs"]
        lines.append(
            f"<li><strong>Chứng từ & Tờ khai:</strong> {dc['documents_verified']}/{dc['documents_total']} chứng từ đã duyệt, "
            f"{len(dc['customs_declarations'])} tờ khai hải quan, {len(dc['action_items'])} đầu việc.</li>"
        )
    lines.append("</ul>")
    return "".join(lines)


def _fallback_hs_advisor(query: str) -> Dict[str, Any]:
    """Safe degraded fallback to local ai_hs_advisor if ai-rag-service container is down."""
    from logistics_wizard.customs_engine.ai_hs_advisor import recommend_hs_codes

    res = recommend_hs_codes(item_description=query, top_k=3, use_llm=False, prefer_postgres=True)
    cands = [
        {
            "hs_code": c.get("hs_code"),
            "description": c.get("description") or c.get("description_vi") or "",
            "score": c.get("confidence_score") or 0,
        }
        for c in (res.get("candidates") or [])[:3]
    ]
    sources = [
        {
            "id": str(n.get("id") or f"note-{idx}"),
            "title": str(n.get("title") or n.get("id") or "Chú giải Biểu thuế"),
            "snippet": str(n.get("text") or n.get("description") or "")[:220],
        }
        for idx, n in enumerate((res.get("legal_notes") or [])[:3])
    ]
    return {
        "success": True,
        "status": "REQUIRES_REVIEW",
        "valid": False,
        "answer_text": "DeepRAG chưa hoàn tất thẩm định. Các mã truy xuất được chỉ là ứng viên.",
        "recommended_hs_code": None,
        "hs_candidates": cands,
        "missing_information": [],
        "missing_legal_evidence": [],
        "sources": sources,
        "cache_hit": False,
    }


def _parse_attachments(raw: Any) -> List[Dict[str, Any]]:
    if not raw:
        return []
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except Exception:
            return []
    if not isinstance(raw, list):
        return []
    out: List[Dict[str, Any]] = []
    for item in raw[:8]:
        if not isinstance(item, dict):
            continue
        atype = str(item.get("type") or "").strip().lower()
        aid = str(item.get("id") or "").strip()
        if atype and aid:
            out.append(
                {
                    "type": atype,
                    "id": aid,
                    "label": str(item.get("label") or aid)[:120],
                    "case_id": str(item.get("case_id") or "").strip(),
                }
            )
    return out



_CLARIFICATION_HEADER = "[Bổ sung thông tin]"


def _plain_user_message(text: str) -> str:
    """Read supplements saved by clients that included UI labels in their message."""
    if not text.startswith(_CLARIFICATION_HEADER + "\n"):
        return text
    facts = []
    for line in text.splitlines()[1:]:
        line = line.strip()
        if line.startswith("• Câu hỏi:"):
            continue
        if line.startswith("↳ Trả lời:"):
            value = line.removeprefix("↳ Trả lời:").strip()
            if value:
                facts.append(value)
        elif line:
            facts.append(line)
    return "\n".join(dict.fromkeys(facts))


def _structured_clarification(
    raw: Any, pending: List[str], followups: List[Dict[str, str]], notes: Any,
) -> str:
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return ""
    if not isinstance(raw, list):
        return ""
    by_question = {f["question"]: f for f in followups}
    facts = []
    for choice in raw:
        if not isinstance(choice, dict):
            continue
        question, answer = choice.get("question"), choice.get("answer")
        if not isinstance(question, str) or question not in pending:
            continue
        if not isinstance(answer, str) or not answer.strip():
            continue
        followup = by_question.get(question, {})
        label = " — ".join(p for p in (followup.get("item"), followup.get("attribute")) if p)
        facts.append(f"{label}: {answer.strip()}" if label else answer.strip())
    if not facts:
        return ""
    if isinstance(notes, str) and notes.strip():
        facts.append(notes.strip())
    return "\n".join(dict.fromkeys(facts))


def handle_copilot_query(
    *,
    query: str,
    case_id: Optional[str] = None,
    session_id: Optional[str] = None,
    drawer: bool = False,
    request_id: Optional[str] = None,
    forced_action: Optional[str] = None,
    attachments: Optional[Any] = None,
    business_task: Optional[str] = None,
    context_document: Optional[str] = None,
    clarification_answers: Any = None,
    clarification_notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Main 4-branch Agentic Copilot entrypoint with isolated per-session memory and optional attachments."""
    if business_task:
        from . import business_tasks

        return business_tasks.analyze(case_id=case_id, task=business_task, document=context_document)

    started = time.perf_counter()
    q = (query or "").strip()
    if not q:
        return {"success": False, "error": "Câu hỏi không được để trống."}

    user = getattr(frappe.session, "user", None) or "Administrator"
    req_id = request_id or str(uuid.uuid4())
    parsed_attachments = _parse_attachments(attachments)
    thinking_steps: List[str] = []

    # Resolve case_id from attachments first, then explicit case_id, then regex in query (no forced default!)
    attached_case = None
    attached_shipment_ids: List[str] = []
    attached_scopes = set()
    for att in parsed_attachments:
        if att["type"] == "case" and not attached_case:
            attached_case = att["id"]
        elif att["type"] == "shipment":
            attached_shipment_ids.append(att["id"])
            if not attached_case and att.get("case_id"):
                attached_case = att["case_id"]
            elif not attached_case and frappe.db.exists("Shipment Tracking", att["id"]):
                attached_case = frappe.db.get_value("Shipment Tracking", att["id"], "trade_case")
        elif att["type"] in {"costing", "customs"}:
            attached_scopes.add(att["type"])

    explicit_case_hint = attached_case or (str(case_id).strip() if case_id else None)
    case_in_q = re.search(r"\b(?:IMP|EXP|TC)-\d{4}-\d{3,5}\b", q, re.IGNORECASE)
    resolved_case_id = (
        case_in_q.group(0).upper()
        if case_in_q
        else (explicit_case_hint if explicit_case_hint else None)
    )

    # 1. Load isolated persistent session memory from MariaDB (strictly scoped by session_id!)
    _emit_progress(req_id, "Đang nạp bộ nhớ riêng của cuộc hội thoại từ MariaDB...", "memory", resolved_case_id, user)
    if session_id and frappe.db.exists("AI Copilot Session", session_id):
        session_doc = get_or_create_session(case_id=resolved_case_id, session_id=session_id, user=user)
    else:
        session_doc = create_new_session(case_id=resolved_case_id, user=user)
    working_state = get_working_state(session_doc)
    display_message = q
    supplied_facts = _structured_clarification(
        clarification_answers,
        working_state.get("pending_questions") or [],
        (working_state.get("last_facts") or {}).get("followups") or [],
        clarification_notes,
    )
    q = supplied_facts or _plain_user_message(q)
    if not q:
        return {"success": False, "error": "Chưa có dữ kiện bổ sung."}
    if working_state.get("active_question") and (
        supplied_facts or display_message.startswith(_CLARIFICATION_HEADER + "\n")
    ):
        forced_action = forced_action or "FOLLOW_UP"
    working_state["supplements"] = [
        plain for text in working_state.get("supplements") or []
        if (plain := _plain_user_message(text))
    ]
    sliding_window = [
        {**turn, "content": _plain_user_message(turn["content"])}
        if turn["role"] == "user" else turn
        for turn in get_sliding_window(session_doc)
    ]
    try:
        frappe.db.commit()
    except Exception:
        pass

    # If user didn't pass attachments on this turn, keep session's saved attachments only if attachments is None
    saved_attachments = (working_state.get("last_facts") or {}).get("attachments") or []
    active_attachments = parsed_attachments if attachments is not None else saved_attachments
    if not resolved_case_id:
        for att in active_attachments:
            if att.get("type") == "case" and att.get("id"):
                resolved_case_id = att["id"]
                break
            if att.get("type") == "shipment" and att.get("case_id"):
                resolved_case_id = att["case_id"]
                break

    # 2. Tier-0 Decision Routing via Quyet-1.0-Small (+ Confidence Gate LLM fallback)
    _emit_progress(
        req_id,
        "Đang phân tích ý định & định tuyến bằng Quyet-1.0-Small (Tầng 0)...",
        "routing",
        resolved_case_id,
        user,
    )
    routing = route_query(
        message=q,
        case_id=resolved_case_id,
        working_state=working_state,
        recent_turns=sliding_window,
        forced_action=forced_action,
    )
    route = routing["route"]
    turn_action = (
        forced_action if forced_action in {"NEW_QUESTION", "FOLLOW_UP"} else routing["turn_action"]
    )
    route_conf = float(routing.get("route_confidence") or 0.0)
    sub_tools = dict(routing.get("sub_tools") or {})
    router_engine = routing.get("router_engine", "Quyet-1.0-Small")

    # Apply user-attached context hints cleanly
    if attached_shipment_ids or any(a.get("type") == "shipment" for a in active_attachments):
        sub_tools["need_tracking"] = True
    if "costing" in attached_scopes or any(a.get("type") == "costing" for a in active_attachments):
        sub_tools["need_costing"] = True
    if "customs" in attached_scopes or any(a.get("type") == "customs" for a in active_attachments):
        sub_tools["need_docs_customs"] = True

    downgraded_note = ""
    use_multi_case_nlq = False
    if route == "ERP_DATA" and not resolved_case_id:
        explicit_case_id = resolve_case_id_from_query(q, None, allow_default_latest=False)
        if explicit_case_id:
            resolved_case_id = explicit_case_id
        elif is_multi_case_analytics_query(q, None):
            use_multi_case_nlq = True
        else:
            resolved_case_id = resolve_case_id_from_query(q, None, allow_default_latest=True)
    elif route == "HYBRID_ERP_RAG" and not resolved_case_id:
        resolved_case_id = resolve_case_id_from_query(q, None, allow_default_latest=False)
        if not resolved_case_id:
            route = "DEEP_RAG"
            downgraded_note = " -> không có mã hồ sơ ERPNext cụ thể nên hạ cấp an toàn về DEEP_RAG"

    if route == "HYBRID_ERP_RAG" and resolved_case_id:
        sp_candidates = select_specialist_agents(q, sub_tools, active_attachments)
        if should_override_hybrid_for_specialist(q, sp_candidates):
            route = "ERP_DATA"
            sp_label = ", ".join(sp_candidates)
            downgraded_note = f" -> chuyên gia tác nghiệp nội bộ ({sp_label}) xử lý trực tiếp qua ERP_DATA"

    att_note = f" | đính kèm={len(active_attachments)}" if active_attachments else ""
    thinking_steps.append(
        f"1. Tầng 0 ({router_engine}, {routing.get('elapsed_ms', 0)}ms): "
        f"route={route} ({route_conf:.0%}) | turn={turn_action}{att_note}{downgraded_note}"
        + (" [LLM Confidence Gate]" if routing.get("fallback_used") else "")
    )

    # 3. Update multi-turn Working State (FOLLOW_UP vs NEW_QUESTION)
    if turn_action == "FOLLOW_UP" and working_state.get("active_question"):
        active_question = working_state["active_question"]
        supplements = [*list(working_state.get("supplements") or []), q]
    else:
        active_question = q
        supplements = []
        working_state["pending_questions"] = []

    sources: List[Dict[str, str]] = []
    answer_html = ""
    cache_hit = False
    rag_status = ""
    new_pending_questions: List[str] = []
    new_followups: List[Dict[str, str]] = []
    last_facts: Dict[str, Any] = dict(working_state.get("last_facts") or {})
    last_facts["attachments"] = active_attachments
    llm_meta: Dict[str, Any] = {}
    agent_used = "orchestrator"
    agents_used: List[str] = []
    nlq_payload: Optional[Dict[str, Any]] = None
    sp_business_analysis: Optional[Dict[str, Any]] = None
    sp_business_analyses: List[Dict[str, Any]] = []
    sp_suggested_actions: List[Dict[str, Any]] = []

    # 4. Dispatch strictly across the 4 branches
    if route == "DIRECT_CHAT":
        _emit_progress(
            req_id,
            "Đang phản hồi trực tiếp qua ai-agent-service (không đụng DB/DeepRAG)...",
            "direct_chat",
            resolved_case_id,
            user,
            route="DIRECT_CHAT",
        )
        thinking_steps.append("2. Nhánh DIRECT_CHAT: Gọi ai-agent-service (bỏ qua MariaDB & DeepRAG).")
        llm_res = synthesize_chat(
            branch="DIRECT_CHAT",
            query=q,
            sliding_window=sliding_window,
        )
        if llm_res.get("ok") and llm_res.get("content_html"):
            meta = llm_res.get("meta") or {}
            llm_meta = {"provider": meta.get("provider"), "model": meta.get("model")}
            answer_html = llm_res["content_html"]
        else:
            answer_html = (
                "<p>Xin chào! Mình là <strong>Logistics AI Copilot</strong>. Bạn có thể hỏi về "
                "chi phí Landed Cost, hành trình vận đơn, chứng từ hồ sơ ERPNext hoặc tra cứu mã HS / quy định hải quan.</p>"
            )

    elif route == "ERP_DATA":
        nlq_handled = False
        if use_multi_case_nlq:
            _emit_progress(
                req_id,
                "Đang lập kế hoạch truy vấn đa hồ sơ qua Analytics AI & Frappe ORM...",
                "erp_analytics",
                None,
                user,
                route="ERP_DATA",
            )
            thinking_steps.append("2. Nhánh ERP_DATA (Multi-case NLQ): Lập query plan an toàn & thực thi Frappe ORM.")
            nlq_res = run_nlq_query(q)
            if nlq_res.get("ok") and nlq_res.get("answer_html"):
                nlq_handled = True
                agent_used = "analytics_agent"
                meta = nlq_res.get("meta") or {}
                llm_meta = {"provider": meta.get("provider"), "model": meta.get("model")}
                answer_html = nlq_res["answer_html"]
                dt = nlq_res.get("doctype") or "Trade Case"
                stats = nlq_res.get("summary_stats") or {}
                total_matched = stats.get("total_matched", 0)
                nlq_payload = {
                    "doctype": dt,
                    "query_plan": nlq_res.get("query_plan") or {},
                    "rows": list(nlq_res.get("rows") or [])[:50],
                    "groups": list(stats.get("groups") or [])[:50],
                    "total_matched": total_matched,
                }
                sources.append(
                    {
                        "id": "ERP-NLQ",
                        "title": f"Thống kê {dt} ({total_matched} bản ghi)",
                        "snippet": (nlq_res.get("query_plan") or {}).get("intent_summary") or q,
                    }
                )
                thinking_steps.append(f"3. Đã truy vấn an toàn {dt} ({total_matched} bản ghi) và tổng hợp kết quả.")
            elif nlq_res.get("unsupported") and nlq_res.get("error"):
                nlq_handled = True
                answer_html = (
                    "<p><strong>Chưa thể truy vấn tự động câu hỏi này:</strong> "
                    f"{html.escape(str(nlq_res['error']))}</p>"
                )
            else:
                if not resolved_case_id:
                    resolved_case_id = resolve_case_id_from_query(q, None, allow_default_latest=True)
                thinking_steps.append("2b. NLQ đa hồ sơ không khớp; chuyển về ngữ cảnh hồ sơ gần nhất.")

        if not nlq_handled:
            specialist_handled = False
            specialists = select_specialist_agents(q, sub_tools, active_attachments) if resolved_case_id else []
            if len(specialists) == 1:
                specialist = specialists[0]
                _emit_progress(
                    req_id,
                    f"Đang điều phối tới chuyên gia AI ({specialist}) cho hồ sơ {resolved_case_id}...",
                    "specialist",
                    resolved_case_id,
                    user,
                    route="ERP_DATA",
                )
                sp_res = dispatch_specialist_agent(
                    specialist,
                    case_id=resolved_case_id,
                    query=q,
                    attachments=active_attachments,
                )
                if sp_res.get("handled") and sp_res.get("answer_html"):
                    specialist_handled = True
                    agent_used = sp_res.get("agent_used") or specialist
                    agents_used = list(sp_res.get("agents_used") or [agent_used])
                    meta = sp_res.get("meta") or {}
                    llm_meta = {"provider": meta.get("provider"), "model": meta.get("model")}
                    answer_html = sp_res["answer_html"]
                    sp_business_analysis = sp_res.get("business_analysis")
                    sp_business_analyses = list(
                        sp_res.get("business_analyses") or ([sp_business_analysis] if sp_business_analysis else [])
                    )
                    sp_suggested_actions = list(sp_res.get("suggested_actions") or [])
                    sources.extend(sp_res.get("sources") or [])
                    thinking_steps.append(f"2. {sp_res.get('thinking_note') or ('Specialist Dispatch: ' + specialist)}")
                elif sp_res.get("reason"):
                    thinking_steps.append(
                        f"2. Specialist Dispatch ({specialist}) chuyển về tổng hợp ERPNext chung: {sp_res['reason']}"
                    )
            elif len(specialists) >= 2:
                labels_str = ", ".join(SPECIALIST_LABELS_VI.get(s, s) for s in specialists)
                _emit_progress(
                    req_id,
                    f"Đang điều phối song song {len(specialists)} chuyên gia ({labels_str}) cho hồ sơ {resolved_case_id}...",
                    "specialist",
                    resolved_case_id,
                    user,
                    route="ERP_DATA",
                )
                thinking_steps.append(
                    f"2. Multi-Agent Fan-out ({len(specialists)} chuyên gia: {', '.join(specialists)}) cho hồ sơ {resolved_case_id}."
                )
                sp_res = dispatch_multi_specialists(
                    specialists,
                    case_id=resolved_case_id,
                    query=q,
                    attachments=active_attachments,
                    sliding_window=sliding_window,
                    on_before_synthesis=lambda succ: _emit_progress(
                        req_id,
                        f"Đang tổng hợp báo cáo liên phòng ban từ {len(succ)} chuyên gia...",
                        "synthesis",
                        resolved_case_id,
                        user,
                        route="ERP_DATA",
                    ),
                )
                for note in sp_res.get("thinking_notes") or []:
                    thinking_steps.append(f"   - {note}")
                if sp_res.get("handled") and sp_res.get("answer_html"):
                    specialist_handled = True
                    agent_used = sp_res.get("agent_used") or "orchestrator"
                    agents_used = list(sp_res.get("agents_used") or [])
                    meta = sp_res.get("meta") or {}
                    llm_meta = {"provider": meta.get("provider"), "model": meta.get("model")}
                    answer_html = sp_res["answer_html"]
                    sp_business_analyses = list(sp_res.get("business_analyses") or [])
                    sp_business_analysis = sp_res.get("business_analysis") or (
                        sp_business_analyses[0] if sp_business_analyses else None
                    )
                    sp_suggested_actions = list(sp_res.get("suggested_actions") or [])
                    sources.extend(sp_res.get("sources") or [])
                elif sp_res.get("reason"):
                    thinking_steps.append(
                        f"   Chuyển về tổng hợp ERPNext chung: {sp_res['reason']}"
                    )

            if not specialist_handled:
                need_costing = bool(sub_tools.get("need_costing"))
                need_tracking = bool(sub_tools.get("need_tracking"))
                need_docs = bool(sub_tools.get("need_docs_customs"))
                need_warehouse = bool(sub_tools.get("need_warehouse"))
                need_exceptions = bool(sub_tools.get("need_exceptions"))
                if not (need_costing or need_tracking or need_docs or need_warehouse or need_exceptions):
                    need_costing = need_tracking = need_docs = True

                active_tools = [
                    name
                    for name, flag in [
                        ("Costing", need_costing),
                        ("Tracking", need_tracking),
                        ("Docs/Customs", need_docs),
                        ("Warehouse", need_warehouse),
                        ("Exceptions", need_exceptions),
                    ]
                    if flag
                ]
                step_msg = f"Đang truy vấn dữ liệu MariaDB ({', '.join(active_tools)}) cho hồ sơ {resolved_case_id}..."
                _emit_progress(req_id, step_msg, "erp_data", resolved_case_id, user, route="ERP_DATA")
                thinking_steps.append(f"2. Nhánh ERP_DATA: {step_msg}")

                erp_facts, erp_sources = collect_erp_context(
                    resolved_case_id,
                    need_costing=need_costing,
                    need_tracking=need_tracking,
                    need_docs_customs=need_docs,
                    include_items=need_docs,
                )
                sources.extend(erp_sources)
                last_facts["erp"] = {
                    "case_id": resolved_case_id,
                    "party": erp_facts.get("party"),
                    "stage": erp_facts.get("current_stage"),
                }

                _emit_progress(
                    req_id,
                    "Đang tổng hợp phân tích từ số liệu thật ERPNext...",
                    "synthesis",
                    resolved_case_id,
                    user,
                    route="ERP_DATA",
                )
                thinking_steps.append(f"3. Đã lấy {len(erp_sources)} nguồn dữ liệu thật từ MariaDB; tổng hợp câu trả lời.")
                llm_res = synthesize_chat(
                    branch="ERP_DATA",
                    query=q,
                    erp_facts=erp_facts,
                    sliding_window=sliding_window,
                )
                if llm_res.get("ok") and llm_res.get("content_html"):
                    meta = llm_res.get("meta") or {}
                    llm_meta = {"provider": meta.get("provider"), "model": meta.get("model")}
                    answer_html = llm_res["content_html"]
                else:
                    answer_html = _render_erp_fallback_html(erp_facts)

    elif route == "DEEP_RAG":
        _emit_progress(
            req_id,
            "Đang chuyển yêu cầu sang DeepRAG pháp lý & mã HS...",
            "rag_retrieve",
            resolved_case_id,
            user,
            route="DEEP_RAG",
        )
        thinking_steps.append(
            "2. Nhánh DEEP_RAG: Gọi trực tiếp ai-rag-service (BGE-M3 + m3/Qwen3 Cascade + Apache AGE + Proof Contract)."
        )
        rag_res = _call_deep_rag_stream(
            query=active_question,
            supplements=supplements,
            erp_context=None,
            request_id=req_id,
            case_id=resolved_case_id,
            user=user,
            thinking_steps=thinking_steps,
            route="DEEP_RAG",
        )
        if not rag_res.get("success"):
            thinking_steps.append(f"3. Fallback sang ai_hs_advisor nội bộ do ai-rag-service lỗi: {rag_res.get('error')}")
            rag_res = _fallback_hs_advisor(active_question + (" " + " ".join(supplements) if supplements else ""))

        cache_hit = bool(rag_res.get("cache_hit"))
        enriched_rag_sources = _enrich_rag_sources(rag_res.get("sources") or [])
        raw_cnt = int(rag_res.get("raw_sources_count") or len(rag_res.get("sources") or []))
        if cache_hit:
            thinking_steps.append(
                f"3. Redis Query Cache HIT — trả kết quả đã truy xuất RAG trước đó "
                f"({len(enriched_rag_sources)} trang PDF / {raw_cnt} đoạn trích dẫn, model={rag_res.get('model')})."
            )
        else:
            thinking_steps.append(
                f"3. Hoàn tất DeepRAG (status={rag_res.get('status')}, model={rag_res.get('model')}, "
                f"{len(enriched_rag_sources)} trang PDF / {raw_cnt} đoạn, {rag_res.get('elapsed_ms', 0)}ms)."
            )

        sources.extend(enriched_rag_sources)
        rag_status = str(rag_res.get("status") or "")
        answer_html = _format_deep_rag_html(
            rag_res,
            enriched_sources=enriched_rag_sources,
            query=active_question,
            supplements=supplements,
        )
        if rag_res.get("status") == "MISSING_PRODUCT_INFO":
            new_pending_questions = list(rag_res.get("missing_information") or [])
            new_followups = list(rag_res.get("followups") or [])
        last_facts["deep_rag"] = {
            "status": rag_res.get("status"),
            "recommended_hs_code": rag_res.get("recommended_hs_code"),
            "candidate_hs": [c.get("hs_code") for c in (rag_res.get("hs_candidates") or [])[:4]],
        }
        llm_meta = {"provider": rag_res.get("provider"), "model": rag_res.get("model")}

    else:  # HYBRID_ERP_RAG
        need_costing = bool(sub_tools.get("need_costing"))
        need_tracking = bool(sub_tools.get("need_tracking"))
        need_docs = bool(sub_tools.get("need_docs_customs")) or True  # Always inspect docs/items for hybrid
        hybrid_specialists = (
            select_specialist_agents(q, sub_tools, active_attachments, max_agents=2)
            if resolved_case_id
            else []
        )

        step_a = f"Bước A: Đang đọc hồ sơ {resolved_case_id} & danh sách mặt hàng từ MariaDB..."
        _emit_progress(req_id, step_a, "erp_data", resolved_case_id, user, route="HYBRID_ERP_RAG")
        thinking_steps.append(f"2. Nhánh HYBRID_ERP_RAG — {step_a}")

        erp_facts, erp_sources = collect_erp_context(
            resolved_case_id,
            need_costing=need_costing or True,
            need_tracking=need_tracking or True,
            need_docs_customs=need_docs,
            include_items=True,
        )
        sources.extend(erp_sources)

        hybrid_jobs: List[Dict[str, Any]] = []
        hybrid_skipped: List[Dict[str, str]] = []
        if hybrid_specialists:
            hybrid_jobs, hybrid_skipped = prepare_specialist_jobs(
                hybrid_specialists,
                case_id=resolved_case_id,
                query=q,
                attachments=active_attachments,
            )
            for sk in hybrid_skipped:
                thinking_steps.append(f"   - {sk['agent']}: bỏ qua ({sk['reason']})")

        item_lines = [
            f"- {it.get('item_name') or it.get('item_code')}: {it.get('description', '')}"
            for it in (erp_facts.get("items") or [])[:5]
        ]
        erp_summary_for_rag = (
            f"Hồ sơ {resolved_case_id} ({erp_facts.get('trade_type')}, đối tác {erp_facts.get('party')}, "
            f"tuyến {erp_facts.get('origin_port')} -> {erp_facts.get('destination_port')}). "
            + ("Danh sách mặt hàng:\n" + "\n".join(item_lines) if item_lines else "")
        )

        def _run_hybrid_http_job(job: Dict[str, Any]) -> Dict[str, Any]:
            t0 = time.perf_counter()
            try:
                raw = job["run_http"]() or {}
                return {
                    **job,
                    "raw_result": raw,
                    "exec_ok": True,
                    "error": "",
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
                }
            except Exception as exc:
                return {
                    **job,
                    "raw_result": {},
                    "exec_ok": False,
                    "error": str(exc),
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
                }

        hybrid_fin: Optional[Dict[str, Any]] = None
        if hybrid_jobs:
            sp_lbl = ", ".join(SPECIALIST_LABELS_VI.get(j["agent"], j["agent"]) for j in hybrid_jobs)
            thinking_steps.append(
                f"3. Bước B: Chạy song song DeepRAG (BGE-M3 + Cascade + Apache AGE) & {len(hybrid_jobs)} chuyên gia ERP ({sp_lbl})..."
            )
            with concurrent.futures.ThreadPoolExecutor(max_workers=min(2, len(hybrid_jobs))) as pool:
                future_jobs = [(job, pool.submit(_run_hybrid_http_job, job)) for job in hybrid_jobs]
                rag_res = _call_deep_rag_stream(
                    query=active_question,
                    supplements=supplements,
                    erp_context=erp_summary_for_rag,
                    request_id=req_id,
                    case_id=resolved_case_id,
                    user=user,
                    thinking_steps=thinking_steps,
                    route="HYBRID_ERP_RAG",
                )
                executed_hybrid: List[Dict[str, Any]] = []
                for job, fut in future_jobs:
                    try:
                        executed_hybrid.append(fut.result(timeout=38.0))
                    except Exception as exc:
                        executed_hybrid.append(
                            {
                                **job,
                                "raw_result": {},
                                "exec_ok": False,
                                "error": f"Timeout/error ({exc})",
                                "elapsed_ms": 38000.0,
                            }
                        )
            hybrid_fin = finalize_specialist_results(executed_hybrid, case_id=resolved_case_id)
            for note in hybrid_fin["timing_notes"]:
                thinking_steps.append(f"   - {note}")
            sources.extend(hybrid_fin["sources"])
            sp_business_analyses = list(hybrid_fin["business_analyses"])
            sp_business_analysis = sp_business_analyses[0] if sp_business_analyses else None
            sp_suggested_actions = list(hybrid_fin["suggested_actions"])
            if hybrid_fin["succeeded_agents"]:
                agents_used = ["deep_rag", *hybrid_fin["succeeded_agents"]]
        else:
            thinking_steps.append("3. Bước B: Gửi ngữ cảnh mặt hàng & câu hỏi vào DeepRAG (BGE-M3 + Cascade + Apache AGE)...")
            rag_res = _call_deep_rag_stream(
                query=active_question,
                supplements=supplements,
                erp_context=erp_summary_for_rag,
                request_id=req_id,
                case_id=resolved_case_id,
                user=user,
                thinking_steps=thinking_steps,
                route="HYBRID_ERP_RAG",
            )

        if not rag_res.get("success"):
            thinking_steps.append(f"   Fallback sang ai_hs_advisor nội bộ: {rag_res.get('error')}")
            rag_res = _fallback_hs_advisor(f"{active_question} {' '.join(item_lines)}")

        cache_hit = bool(rag_res.get("cache_hit"))
        enriched_rag_sources = _enrich_rag_sources(rag_res.get("sources") or [])
        sources.extend(enriched_rag_sources)
        if rag_res.get("status") == "MISSING_PRODUCT_INFO":
            new_pending_questions = list(rag_res.get("missing_information") or [])
            new_followups = list(rag_res.get("followups") or [])

        _emit_progress(
            req_id,
            "Bước C: Đang tổng hợp báo cáo thống nhất kết hợp dữ liệu ERPNext và căn cứ DeepRAG...",
            "synthesis",
            resolved_case_id,
            user,
            route="HYBRID_ERP_RAG",
        )
        thinking_steps.append("4. Bước C: Tổng hợp báo cáo liên miền (MariaDB + Chuyên gia + DeepRAG).")

        deep_rag_summary = {
            "status": rag_res.get("status"),
            "recommended_hs_code": rag_res.get("recommended_hs_code"),
            "answer_text": rag_res.get("answer_text"),
            "hs_candidates": (rag_res.get("hs_candidates") or [])[:4],
            "missing_information": rag_res.get("missing_information") or [],
        }
        hybrid_reports = (hybrid_fin or {}).get("specialist_reports") or None
        llm_res = synthesize_chat(
            branch="HYBRID_ERP_RAG",
            query=q,
            erp_facts=erp_facts,
            deep_rag_result=deep_rag_summary,
            specialist_reports=hybrid_reports,
            sliding_window=sliding_window,
        )
        if llm_res.get("ok") and llm_res.get("content_html"):
            meta = llm_res.get("meta") or {}
            llm_meta = {"provider": meta.get("provider"), "model": meta.get("model")}
            answer_html = llm_res["content_html"]
        else:
            sp_fallback = (
                "<hr/>" + render_multi_specialist_fallback_html(hybrid_fin["rendered_sections"])
                if hybrid_fin and hybrid_fin.get("rendered_sections")
                else ""
            )
            answer_html = _render_erp_fallback_html(erp_facts) + sp_fallback + "<hr/>" + _format_deep_rag_html(rag_res)

        last_facts.update(
            {
                "erp": {"case_id": resolved_case_id, "party": erp_facts.get("party")},
                "deep_rag": {
                    "status": rag_res.get("status"),
                    "recommended_hs_code": rag_res.get("recommended_hs_code"),
                },
            }
        )

    # 5. Persist turn + updated Working State into MariaDB
    last_facts["followups"] = new_followups
    new_working_state = {
        "active_question": active_question,
        "supplements": supplements[-6:],
        "pending_questions": new_pending_questions,
        "last_facts": last_facts,
    }
    elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
    thinking_text = "\n".join(thinking_steps)

    persisted_session_id = getattr(session_doc, "name", None)
    try:
        saved_id = save_turn(
            session_doc,
            user_message=display_message,
            assistant_html=answer_html,
            route_used=route,
            confidence=route_conf,
            turn_action=turn_action,
            thinking=thinking_text,
            sources=sources,
            working_state=new_working_state,
            cache_hit=cache_hit,
            elapsed_ms=elapsed_ms,
        )
        if saved_id:
            persisted_session_id = saved_id
    except Exception as save_exc:
        logger.warning("Could not persist Copilot session turn: %s", save_exc)

    _emit_progress(req_id, "Hoàn tất xử lý.", "done", resolved_case_id, user, route=route)

    return {
        "success": True,
        "request_id": req_id,
        "session_id": persisted_session_id,
        "query": display_message,
        "case_id": resolved_case_id,
        "route": route,
        "route_label": ROUTE_LABELS_VI.get(route, route),
        "route_confidence": route_conf,
        "router_engine": router_engine,
        "turn_action": turn_action,
        "sub_tools": sub_tools,
        "agent_used": agent_used,
        "agents_used": agents_used,
        "cache_hit": cache_hit,
        "elapsed_ms": elapsed_ms,
        "llm": llm_meta,
        "rag_status": rag_status,
        "active_question": active_question,
        "attachments": active_attachments,
        "pending_questions": new_pending_questions,
        "answer": answer_html,
        "thinking": thinking_text,
        "sources": sources,
        "nlq_payload": nlq_payload,
        "business_analysis": sp_business_analysis,
        "business_analyses": sp_business_analyses,
        "suggested_actions": sp_suggested_actions,
    }
