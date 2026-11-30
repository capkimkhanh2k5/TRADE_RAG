"""4-Branch Agentic Copilot Orchestrator (Quyet-1.0-Small + MariaDB Memory + DeepRAG + Realtime WebSocket)."""

from __future__ import annotations

import html
import json
import logging
import os
import time
import uuid
from typing import Any, Dict, List, Optional

import frappe
import requests

from .erp_tools import collect_erp_context, resolve_case_id_from_query
from .llm_client import chat_completion, markdown_to_safe_html
from .router_client import route_query
from .session_store import (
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


def _emit_progress(request_id: str, step: str, stage: str, case_id: Optional[str], user: str) -> None:
    """Push live thinking step over Frappe Socket.IO and mirror into Redis for polling fallback."""
    payload = {
        "request_id": request_id,
        "step": step,
        "stage": stage,
        "case_id": case_id,
    }
    try:
        cache_key = f"copilot_progress:{request_id}"
        existing = frappe.cache.get_value(cache_key) or []
        if not isinstance(existing, list):
            existing = []
        existing.append({"step": step, "stage": stage})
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


def _call_deep_rag_stream(
    *,
    query: str,
    supplements: List[str],
    erp_context: Optional[str],
    request_id: str,
    case_id: Optional[str],
    user: str,
    thinking_steps: List[str],
) -> Dict[str, Any]:
    """Stream progress from ai-rag-service /deep-rag-stream and forward events via WebSocket."""
    payload: Dict[str, Any] = {
        "query": query,
        "supplements": supplements,
        "erp_context": erp_context,
        "use_cache": True,
    }
    try:
        with requests.post(
            f"{AI_RAG_SERVICE_URL}/deep-rag-stream",
            json=payload,
            stream=True,
            timeout=(10, 240),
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
                    _emit_progress(request_id, step_msg, "deep_rag", case_id, user)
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


def _format_deep_rag_html(rag_res: Dict[str, Any]) -> str:
    """Format validated DeepRAG answer, HS recommendation, and clarification prompts into clean HTML."""
    parts: List[str] = []
    status = str(rag_res.get("status") or "")
    hs_code = rag_res.get("recommended_hs_code")
    answer_text = str(rag_res.get("answer_text") or "").strip()

    if status == "RECOMMENDATION" and hs_code:
        parts.append(
            f'<p><strong>Mã HS đề xuất tham khảo:</strong> <code>{html.escape(str(hs_code))}</code> '
            f'<span style="color:#64748b;font-size:12px;">(Cần cán bộ XNK kiểm tra & phê duyệt)</span></p>'
        )
    elif status == "MISSING_PRODUCT_INFO":
        parts.append(
            '<p><strong style="color:#d97706;">Cần bổ sung thông số kỹ thuật trước khi chốt mã HS:</strong></p>'
        )

    if answer_text:
        parts.append(markdown_to_safe_html(answer_text))

    missing_info = rag_res.get("missing_information") or []
    if missing_info:
        items_html = "".join(f"<li>{html.escape(str(m))}</li>" for m in missing_info)
        parts.append(
            f"<p><strong>Thông tin cần bạn bổ sung ở lượt tiếp theo:</strong></p><ul>{items_html}</ul>"
        )

    missing_legal = rag_res.get("missing_legal_evidence") or []
    if missing_legal:
        items_html = "".join(f"<li>{html.escape(str(m))}</li>" for m in missing_legal)
        parts.append(f"<p><strong>Lưu ý phạm vi căn cứ pháp lý:</strong></p><ul>{items_html}</ul>")

    hs_cands = rag_res.get("hs_candidates") or []
    if hs_cands and status != "ANSWERED":
        cand_rows = "".join(
            f"<li><code>{html.escape(str(c.get('hs_code')))}</code> — {html.escape(str(c.get('description') or ''))}</li>"
            for c in hs_cands[:3]
        )
        parts.append(f"<p><strong>Ứng viên mã HS liên quan trong Biểu thuế:</strong></p><ul>{cand_rows}</ul>")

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

    res = recommend_hs_codes(item_description=query, top_k=3, use_llm=True, prefer_postgres=True)
    cands = [
        {
            "hs_code": c.get("hs_code"),
            "description": c.get("description") or c.get("description_vi") or "",
            "score": c.get("confidence_score") or 0,
        }
        for c in (res.get("candidates") or [])[:3]
    ]
    primary = res.get("primary_recommendation") or {}
    llm_reason = res.get("llm_reasoning") or {}
    rationale = llm_reason.get("gir_rationale_vi") if isinstance(llm_reason, dict) else ""
    answer_txt = rationale or (
        f"Đề xuất mã HS **{primary.get('hs_code')}**: {primary.get('description', '')}"
        if primary.get("hs_code")
        else "Chưa tìm thấy mã HS phù hợp."
    )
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
        "status": "RECOMMENDATION" if primary.get("hs_code") else "REQUIRES_REVIEW",
        "valid": True,
        "answer_text": answer_txt,
        "recommended_hs_code": primary.get("hs_code"),
        "hs_candidates": cands,
        "missing_information": [],
        "missing_legal_evidence": [],
        "sources": sources,
        "cache_hit": False,
    }


def handle_copilot_query(
    *,
    query: str,
    case_id: Optional[str] = None,
    session_id: Optional[str] = None,
    drawer: bool = False,
    request_id: Optional[str] = None,
    forced_action: Optional[str] = None,
) -> Dict[str, Any]:
    """Main 4-branch Agentic Copilot entrypoint."""
    started = time.perf_counter()
    q = (query or "").strip()
    if not q:
        return {"success": False, "error": "Câu hỏi không được để trống."}

    user = getattr(frappe.session, "user", None) or "Administrator"
    req_id = request_id or str(uuid.uuid4())
    resolved_case_id = resolve_case_id_from_query(q, case_id)
    thinking_steps: List[str] = []

    # 1. Load persistent session memory from MariaDB
    _emit_progress(req_id, "Đang nạp bộ nhớ hội thoại từ MariaDB...", "memory", resolved_case_id, user)
    session_doc = get_or_create_session(case_id=resolved_case_id, session_id=session_id, user=user)
    working_state = get_working_state(session_doc)
    sliding_window = get_sliding_window(session_doc)
    try:
        frappe.db.commit()
    except Exception:
        pass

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
    turn_action = routing["turn_action"]
    route_conf = float(routing.get("route_confidence") or 0.0)
    sub_tools = routing.get("sub_tools") or {}
    router_engine = routing.get("router_engine", "Quyet-1.0-Small")

    thinking_steps.append(
        f"1. Tầng 0 ({router_engine}, {routing.get('elapsed_ms', 0)}ms): "
        f"route={route} ({route_conf:.0%}) | turn={turn_action}"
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
    new_pending_questions: List[str] = []
    last_facts: Dict[str, Any] = dict(working_state.get("last_facts") or {})
    llm_meta: Dict[str, Any] = {}

    # 4. Dispatch strictly across the 4 branches
    if route == "DIRECT_CHAT":
        _emit_progress(req_id, "Đang phản hồi trực tiếp qua LLM (không đụng DB/DeepRAG)...", "direct_chat", resolved_case_id, user)
        thinking_steps.append("2. Nhánh DIRECT_CHAT: Gọi thẳng LLM qua CLIProxyAPI/Groq (bỏ qua MariaDB & DeepRAG).")
        messages = [
            {
                "role": "system",
                "content": (
                    "Bạn là Logistics AI Copilot của hệ thống ERPNext Xuất Nhập Khẩu & Hải quan Việt Nam. "
                    "Trả lời thân thiện, ngắn gọn, rõ ràng bằng tiếng Việt. "
                    "Nếu người dùng hỏi bạn làm được gì, hãy nêu ngắn gọn 4 khả năng: "
                    "(1) tra cứu chi phí Landed Cost & LCV, (2) theo dõi vận đơn/tàu/ETA & ngoại lệ, "
                    "(3) phân loại mã HS & đối chiếu pháp luật hải quan (TT31, TT85, NĐ26, GIR 1-6) qua DeepRAG + Apache AGE, "
                    "và (4) phân tích liên miền kết hợp dữ liệu hồ sơ ERPNext với biểu thuế HS."
                ),
            },
            *sliding_window[-6:],
            {"role": "user", "content": q},
        ]
        llm_res = chat_completion(messages, temperature=0.3, max_tokens=600, fast=True)
        if llm_res.get("success"):
            llm_meta = {"provider": llm_res.get("provider"), "model": llm_res.get("model")}
            answer_html = markdown_to_safe_html(llm_res["content"])
        else:
            answer_html = (
                "<p>Xin chào! Mình là <strong>Logistics AI Copilot</strong>. Bạn có thể hỏi về "
                "chi phí Landed Cost, hành trình vận đơn, chứng từ hồ sơ ERPNext hoặc tra cứu mã HS / quy định hải quan.</p>"
            )

    elif route == "ERP_DATA":
        need_costing = bool(sub_tools.get("need_costing"))
        need_tracking = bool(sub_tools.get("need_tracking"))
        need_docs = bool(sub_tools.get("need_docs_customs"))
        if not (need_costing or need_tracking or need_docs):
            need_costing = need_tracking = need_docs = True

        active_tools = [
            name
            for name, flag in [
                ("Costing", need_costing),
                ("Tracking", need_tracking),
                ("Docs/Customs", need_docs),
            ]
            if flag
        ]
        step_msg = f"Đang truy vấn dữ liệu MariaDB ({', '.join(active_tools)}) cho hồ sơ {resolved_case_id}..."
        _emit_progress(req_id, step_msg, "erp_data", resolved_case_id, user)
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

        _emit_progress(req_id, "Đang tổng hợp phân tích từ số liệu thật ERPNext...", "synthesis", resolved_case_id, user)
        thinking_steps.append(f"3. Đã lấy {len(erp_sources)} nguồn dữ liệu thật từ MariaDB; tổng hợp câu trả lời.")
        messages = [
            {
                "role": "system",
                "content": (
                    "Bạn là chuyên viên phân tích Logistics & Xuất Nhập Khẩu trên ERPNext. "
                    "BẮT BUỘC chỉ sử dụng số liệu có trong JSON `erp_facts` bên dưới, tuyệt đối không bịa thêm số liệu. "
                    "Trả lời bằng tiếng Việt ngắn gọn, có gạch đầu dòng rõ ràng, nêu nổi bật các con số quan trọng và cảnh báo nếu có."
                ),
            },
            *sliding_window[-4:],
            {
                "role": "user",
                "content": (
                    f"Câu hỏi người dùng: {q}\n\n"
                    f"Dữ liệu thực tế từ MariaDB (`erp_facts`):\n"
                    f"{json.dumps(erp_facts, ensure_ascii=False, default=str)}"
                ),
            },
        ]
        llm_res = chat_completion(messages, temperature=0.1, max_tokens=900, fast=True)
        if llm_res.get("success"):
            llm_meta = {"provider": llm_res.get("provider"), "model": llm_res.get("model")}
            answer_html = markdown_to_safe_html(llm_res["content"])
        else:
            answer_html = _render_erp_fallback_html(erp_facts)

    elif route == "DEEP_RAG":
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
        )
        if not rag_res.get("success"):
            thinking_steps.append(f"3. Fallback sang ai_hs_advisor nội bộ do ai-rag-service lỗi: {rag_res.get('error')}")
            rag_res = _fallback_hs_advisor(active_question + (" " + " ".join(supplements) if supplements else ""))

        cache_hit = bool(rag_res.get("cache_hit"))
        if cache_hit:
            thinking_steps.append("3. Redis Query Cache HIT — trả kết quả tức thì (< 50ms).")
        else:
            thinking_steps.append(
                f"3. Hoàn tất DeepRAG (status={rag_res.get('status')}, model={rag_res.get('model')}, "
                f"{rag_res.get('elapsed_ms', 0)}ms)."
            )

        sources.extend(rag_res.get("sources") or [])
        answer_html = _format_deep_rag_html(rag_res)
        if rag_res.get("status") == "MISSING_PRODUCT_INFO":
            new_pending_questions = list(rag_res.get("missing_information") or [])
        last_facts["deep_rag"] = {
            "status": rag_res.get("status"),
            "recommended_hs_code": rag_res.get("recommended_hs_code"),
            "candidate_hs": [c.get("hs_code") for c in (rag_res.get("hs_candidates") or [])[:3]],
        }
        llm_meta = {"provider": rag_res.get("provider"), "model": rag_res.get("model")}

    else:  # HYBRID_ERP_RAG
        need_costing = bool(sub_tools.get("need_costing"))
        need_tracking = bool(sub_tools.get("need_tracking"))
        need_docs = bool(sub_tools.get("need_docs_customs")) or True  # Always inspect docs/items for hybrid

        step_a = f"Bước A: Đang đọc hồ sơ {resolved_case_id} & danh sách mặt hàng từ MariaDB..."
        _emit_progress(req_id, step_a, "erp_data", resolved_case_id, user)
        thinking_steps.append(f"2. Nhánh HYBRID_ERP_RAG — {step_a}")

        erp_facts, erp_sources = collect_erp_context(
            resolved_case_id,
            need_costing=need_costing or True,
            need_tracking=need_tracking or True,
            need_docs_customs=need_docs,
            include_items=True,
        )
        sources.extend(erp_sources)

        item_lines = [
            f"- {it.get('item_name') or it.get('item_code')}: {it.get('description', '')}"
            for it in (erp_facts.get("items") or [])[:5]
        ]
        erp_summary_for_rag = (
            f"Hồ sơ {resolved_case_id} ({erp_facts.get('trade_type')}, đối tác {erp_facts.get('party')}, "
            f"tuyến {erp_facts.get('origin_port')} -> {erp_facts.get('destination_port')}). "
            + ("Danh sách mặt hàng:\n" + "\n".join(item_lines) if item_lines else "")
        )

        thinking_steps.append("3. Bước B: Gửi ngữ cảnh mặt hàng & câu hỏi vào DeepRAG (BGE-M3 + Cascade + Apache AGE)...")
        rag_res = _call_deep_rag_stream(
            query=active_question,
            supplements=supplements,
            erp_context=erp_summary_for_rag,
            request_id=req_id,
            case_id=resolved_case_id,
            user=user,
            thinking_steps=thinking_steps,
        )
        if not rag_res.get("success"):
            thinking_steps.append(f"   Fallback sang ai_hs_advisor nội bộ: {rag_res.get('error')}")
            rag_res = _fallback_hs_advisor(f"{active_question} {' '.join(item_lines)}")

        cache_hit = bool(rag_res.get("cache_hit"))
        sources.extend(rag_res.get("sources") or [])
        if rag_res.get("status") == "MISSING_PRODUCT_INFO":
            new_pending_questions = list(rag_res.get("missing_information") or [])

        _emit_progress(
            req_id,
            "Bước C: Đang tổng hợp báo cáo thống nhất kết hợp dữ liệu ERPNext và căn cứ DeepRAG...",
            "synthesis",
            resolved_case_id,
            user,
        )
        thinking_steps.append("4. Bước C: Tổng hợp báo cáo liên miền (MariaDB + DeepRAG).")

        hybrid_payload = {
            "erp_facts": erp_facts,
            "deep_rag_result": {
                "status": rag_res.get("status"),
                "recommended_hs_code": rag_res.get("recommended_hs_code"),
                "answer_text": rag_res.get("answer_text"),
                "hs_candidates": (rag_res.get("hs_candidates") or [])[:3],
                "missing_information": rag_res.get("missing_information") or [],
            },
        }
        messages = [
            {
                "role": "system",
                "content": (
                    "Bạn là trợ lý chuyên gia ERPNext Logistics & Hải quan Việt Nam. "
                    "Hãy tổng hợp MỘT câu trả lời thống nhất bằng tiếng Việt từ hai nguồn dữ liệu thật: "
                    "`erp_facts` (MariaDB) và `deep_rag_result` (PostgreSQL DeepRAG + Apache AGE). "
                    "Quy tắc bắt buộc:\n"
                    "1. Giữ chính xác 100% số liệu chi phí, ETA, vận đơn từ `erp_facts`.\n"
                    "2. Giữ chính xác mã HS, căn cứ pháp lý và các câu hỏi cần bổ sung (nếu `MISSING_PRODUCT_INFO`) từ `deep_rag_result`; không tự bịa mã HS ngoài danh sách đã truy xuất.\n"
                    "3. Trình bày gọn gàng thành 2 phần rõ ràng: (I) Tình trạng hồ sơ ERPNext và (II) Phân tích Mã HS & Pháp lý Hải quan."
                ),
            },
            *sliding_window[-4:],
            {
                "role": "user",
                "content": (
                    f"Câu hỏi người dùng: {q}\n\n"
                    f"Dữ liệu đầu vào:\n{json.dumps(hybrid_payload, ensure_ascii=False, default=str)}"
                ),
            },
        ]
        llm_res = chat_completion(messages, temperature=0.1, max_tokens=1200, fast=True)
        if llm_res.get("success"):
            llm_meta = {"provider": llm_res.get("provider"), "model": llm_res.get("model")}
            answer_html = markdown_to_safe_html(llm_res["content"])
        else:
            answer_html = _render_erp_fallback_html(erp_facts) + "<hr/>" + _format_deep_rag_html(rag_res)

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
            user_message=q,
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

    _emit_progress(req_id, "Hoàn tất xử lý.", "done", resolved_case_id, user)

    return {
        "success": True,
        "request_id": req_id,
        "session_id": persisted_session_id,
        "query": q,
        "case_id": resolved_case_id,
        "route": route,
        "route_label": ROUTE_LABELS_VI.get(route, route),
        "route_confidence": route_conf,
        "router_engine": router_engine,
        "turn_action": turn_action,
        "sub_tools": sub_tools,
        "cache_hit": cache_hit,
        "elapsed_ms": elapsed_ms,
        "llm": llm_meta,
        "pending_questions": new_pending_questions,
        "answer": answer_html,
        "thinking": thinking_text,
        "sources": sources,
    }
