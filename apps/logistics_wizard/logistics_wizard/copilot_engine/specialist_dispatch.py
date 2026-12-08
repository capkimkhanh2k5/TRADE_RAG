"""Copilot Specialist Dispatch: route single-case chat questions to 1 or multiple domain specialist agents."""

from __future__ import annotations

import concurrent.futures
import html
import logging
import re
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    import frappe
except ImportError:
    frappe = None

from .agent_client import generate_case_digest, sanitize_agent_html, synthesize_chat

logger = logging.getLogger("logistics_wizard.copilot.specialist_dispatch")

SPECIALIST_LABELS_VI: Dict[str, str] = {
    "tracking_agent": "Vận tải & DEM/DET",
    "costing_agent": "Chi phí & LCV",
    "warehouse_agent": "Kho & Kiểm đếm",
    "exception_agent": "Sự cố & Ngoại lệ",
    "document_agent": "Chứng từ & Incoterms",
    "customs_drafter": "Mô tả VNACCS",
    "case_agent": "Tổng hợp Hồ sơ",
}

_HTML_TAG_RE = re.compile(r"<[^>]+>")

_TRACKING_INTENT_RE = re.compile(
    r"\b(?:dem\s*/?\s*det|demurrage|detention|free[\s-]*time|lưu\s*bãi|lưu\s*cont|storage|"
    r"dự\s*báo\s*trễ|nguy\s*cơ\s*trễ|rớt\s*tàu|roll[\s-]*over|cut[\s-]*off|vgm|"
    r"tin\s*nhắn\s*(?:hãng\s*tàu|forwarder)|xin\s*gia\s*hạn)\b",
    re.IGNORECASE,
)
_TRACKING_RISK_RE = re.compile(r"\b(?:rủi\s*ro|trễ|chậm|phạt|cảnh\s*báo|gia\s*hạn)\b", re.IGNORECASE)
_CUSTOMS_DRAFT_RE = re.compile(
    r"\b(?:chuẩn\s*hóa\s*mô\s*tả|soạn\s*mô\s*tả|mô\s*tả\s*khai\s*báo|tên\s*hàng\s*vnaccs)\b",
    re.IGNORECASE,
)
_DOC_CHECKLIST_RE = re.compile(
    r"\b(?:checklist\s*chứng\s*từ|thiếu\s*chứng\s*từ|chứng\s*từ\s*còn\s*thiếu|cần\s*chứng\s*từ\s*gì|"
    r"rà\s*soát\s*chứng\s*từ|c/o\s*theo\s*incoterm|kiểm\s*tra\s*(?:bộ\s*)?chứng\s*từ|"
    r"tư\s*vấn\s*chứng\s*từ)\b",
    re.IGNORECASE,
)
_COSTING_INTENT_RE = re.compile(
    r"\b(?:phân\s*tích\s*chi\s*phí|phân\s*bổ\s*lcv|phương\s*án\s*phân\s*bổ|"
    r"biến\s*động\s*chi\s*phí|đề\s*xuất\s*phân\s*bổ)\b",
    re.IGNORECASE,
)
_LANDED_COST_RE = re.compile(r"\b(?:landed\s*cost|lcv|vas\s*02|giá\s*vốn)\b", re.IGNORECASE)
_ANALYZE_VERB_RE = re.compile(r"\b(?:phân\s*tích|đánh\s*giá|đề\s*xuất|kiểm\s*tra|tư\s*vấn|rà\s*soát)\b", re.IGNORECASE)
_WAREHOUSE_INTENT_RE = re.compile(
    r"\b(?:kiểm\s*đếm|chênh\s*lệch\s*kho|hàng\s*thiếu|hàng\s*hỏng|"
    r"phiếu\s*kho|biên\s*bản\s*kho|roroc|cor|giám\s*định\s*tổn\s*thất|thư\s*dự\s*kháng)\b",
    re.IGNORECASE,
)
_EXCEPTION_INTENT_RE = re.compile(
    r"\b(?:phân\s*tích\s*sự\s*cố|xử\s*lý\s*sự\s*cố|giao\s*việc\s*sự\s*cố|"
    r"điểm\s*nghẽn\s*sự\s*cố|ngoại\s*lệ\s*đang\s*mở)\b",
    re.IGNORECASE,
)
_DIGEST_INTENT_RE = re.compile(
    r"\b(?:tóm\s*tắt\s*nhanh|executive\s*summary|tóm\s*tắt\s*lãnh\s*đạo|digest\s*hồ\s*sơ|tóm\s*tắt\s*tổng\s*quan)\b",
    re.IGNORECASE,
)
_RAG_LEGAL_OVERRIDE_RE = re.compile(
    r"\b(?:mã\s*hs|hs\s*code|phân\s*loại\s*hàng|áp\s*mã|thông\s*tư|nghị\s*định|"
    r"gir|chú\s*giải|biểu\s*thuế|thuế\s*suất|căn\s*cứ\s*pháp\s*lý|luật\s*hải\s*quan)\b",
    re.IGNORECASE,
)


def _has_specialist_list(specialist_or_list: Any) -> bool:
    if isinstance(specialist_or_list, (list, tuple, set)):
        return bool([s for s in specialist_or_list if s])
    return bool(specialist_or_list)


def should_override_hybrid_for_specialist(query: str, specialist: Any) -> bool:
    """Return True when pure ERP specialist task(s) should run directly instead of HYBRID_ERP_RAG."""
    if not _has_specialist_list(specialist):
        return False
    return _RAG_LEGAL_OVERRIDE_RE.search(query or "") is None


def select_specialist_agents(
    query: str,
    sub_tools: Optional[Dict[str, Any]] = None,
    attachments: Optional[List[Dict[str, Any]]] = None,
    *,
    max_agents: int = 3,
) -> List[str]:
    """Select 1..max_agents focused single-case specialist agents, or [] for unified ERP synthesis."""
    q = (query or "").strip()
    if not q or max_agents < 1:
        return []
    st = dict(sub_tools or {})
    atts = list(attachments or [])

    matches: List[str] = []

    has_tracking_att = any(isinstance(a, dict) and a.get("type") == "shipment" for a in atts)
    if _TRACKING_INTENT_RE.search(q) or ((bool(st.get("need_tracking")) or has_tracking_att) and _TRACKING_RISK_RE.search(q)):
        matches.append("tracking_agent")

    if _CUSTOMS_DRAFT_RE.search(q):
        matches.append("customs_drafter")

    if _DOC_CHECKLIST_RE.search(q):
        matches.append("document_agent")

    if _COSTING_INTENT_RE.search(q) or (_LANDED_COST_RE.search(q) and _ANALYZE_VERB_RE.search(q)):
        matches.append("costing_agent")

    if _WAREHOUSE_INTENT_RE.search(q):
        matches.append("warehouse_agent")

    if _EXCEPTION_INTENT_RE.search(q):
        matches.append("exception_agent")

    if _DIGEST_INTENT_RE.search(q):
        matches.append("case_agent")

    unique_matches = list(dict.fromkeys(matches))
    return unique_matches[:max_agents]


def select_specialist_agent(
    query: str,
    sub_tools: Optional[Dict[str, Any]] = None,
    attachments: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """Backward-compatible single-specialist selector: returns agent name only when exactly 1 matches."""
    agents = select_specialist_agents(query, sub_tools, attachments, max_agents=3)
    if len(agents) != 1:
        return None
    return agents[0]


def _resolve_shipment_for_case(case_id: str, attachments: Optional[List[Dict[str, Any]]]) -> Optional[str]:
    for att in attachments or []:
        if isinstance(att, dict) and att.get("type") == "shipment" and att.get("id"):
            return str(att["id"])
    if frappe and getattr(frappe, "db", None):
        rows = frappe.get_list(
            "Shipment Tracking",
            filters={"trade_case": case_id},
            pluck="name",
            order_by="modified desc",
            limit=1,
        )
        if rows:
            return str(rows[0])
    return None


def _resolve_customs_for_case(case_id: str, attachments: Optional[List[Dict[str, Any]]]) -> Optional[str]:
    for att in attachments or []:
        if isinstance(att, dict) and att.get("type") == "customs" and att.get("id"):
            return str(att["id"])
    if frappe and getattr(frappe, "db", None):
        rows = frappe.get_list(
            "Customs Declaration",
            filters={"trade_case": case_id},
            pluck="name",
            order_by="modified desc",
            limit=1,
        )
        if rows:
            return str(rows[0])
    return None


def _render_tracking_html(res: Dict[str, Any], shipment_name: str) -> str:
    pred = res.get("predictive_delay") or {}
    guard = res.get("free_time_guardian") or {}
    delay_days = pred.get("predicted_delay_days", 0)
    risk_level = html.escape(str(pred.get("risk_level") or "Low"))
    guard_msg = html.escape(str(guard.get("message") or ""))
    body_html = sanitize_agent_html(str(res.get("analysis_html") or ""))

    parts = [
        f"<p><strong>Chuyên gia Vận tải &amp; DEM/DET ({html.escape(shipment_name)}):</strong> "
        f"Dự báo trễ <strong>{delay_days} ngày</strong> ({risk_level}) &bull; {guard_msg}</p>",
        body_html,
    ]
    actions = [a for a in (res.get("recommended_actions") or []) if isinstance(a, dict)]
    if actions:
        items_li = "".join(
            f"<li><strong>[{html.escape(str(a.get('urgency') or 'Medium'))}] "
            f"{html.escape(str(a.get('owner_role') or 'Vận tải'))}:</strong> "
            f"{html.escape(str(a.get('title') or ''))}"
            + (f" — {html.escape(str(a.get('rationale') or ''))}" if a.get("rationale") else "")
            + "</li>"
            for a in actions[:6]
        )
        parts.append(f"<h4>Hành động phối hợp đề xuất (Tham khảo)</h4><ul>{items_li}</ul>")

    draft = str(res.get("partner_message_draft") or "").strip()
    if draft:
        parts.append(
            "<h4>Tin nhắn nháp gửi Hãng tàu / Forwarder (Kiểm tra trước khi gửi)</h4>"
            f"<p><code>{html.escape(draft)}</code></p>"
        )
    return sanitize_agent_html("".join(parts))


def _render_business_html(res: Dict[str, Any], task: str) -> str:
    ba = res.get("business_analysis") or {}
    base_html = sanitize_agent_html(str(res.get("answer") or ba.get("answer") or ""))
    actions = [a for a in (ba.get("actions") or []) if isinstance(a, dict)]

    extras: List[str] = []
    previews = [a for a in actions if a.get("kind") == "preview"]
    if task == "cost" and previews:
        li = "".join(
            f"<li><strong>{html.escape(str(a.get('label') or a.get('rule') or ''))}:</strong> "
            f"{html.escape(str(a.get('reason') or ''))}</li>"
            for a in previews[:4]
        )
        extras.append(f"<h4>Phương án phân bổ LCV đề xuất</h4><ul>{li}</ul>")

    handling = [a for a in actions if a.get("kind") == "handling"]
    if task == "warehouse" and handling:
        extras.append(
            "<h4>Nội dung đề xuất xử lý chênh lệch kho (Bản nháp)</h4>"
            f"<p>{html.escape(str(handling[0].get('notes') or ''))}</p>"
        )

    assignments = [a for a in actions if a.get("kind") == "assignment"]
    if task in ("warehouse", "exception") and assignments:
        li = "".join(
            f"<li><strong>[{html.escape(str(a.get('priority') or 'Medium'))}] "
            f"{html.escape(str(a.get('department') or ''))}:</strong> "
            f"{html.escape(str(a.get('action_title') or ''))}"
            + (f" — {html.escape(str(a.get('notes') or ''))}" if a.get("notes") else "")
            + "</li>"
            for a in assignments[:6]
        )
        extras.append(f"<h4>Đầu việc đề xuất (Chưa tự tạo bản ghi)</h4><ul>{li}</ul>")

    return sanitize_agent_html(base_html + "".join(extras))


def _render_document_checklist_html(res: Dict[str, Any], case_id: str) -> str:
    summary_html = sanitize_agent_html(str(res.get("summary_html") or ""))
    recs = [r for r in (res.get("missing_or_recommended") or []) if isinstance(r, dict)]
    notes = [str(n) for n in (res.get("compliance_notes") or []) if str(n or "").strip()]
    parts = [summary_html]
    if recs:
        li = "".join(
            f"<li><strong>[{html.escape(str(r.get('priority') or 'Recommended'))}] "
            f"{html.escape(str(r.get('document_name') or ''))}</strong>"
            + (f" (<code>{html.escape(str(r.get('document_code')))}</code>)" if r.get("document_code") else "")
            + (f": {html.escape(str(r.get('reason') or ''))}" if r.get("reason") else "")
            + "</li>"
            for r in recs[:15]
        )
        parts.append(f"<h4>Danh mục chứng từ cần rà soát cho {html.escape(case_id)}</h4><ul>{li}</ul>")
    if notes:
        li = "".join(f"<li>{html.escape(n)}</li>" for n in notes[:8])
        parts.append(f"<h4>Lưu ý tuân thủ Incoterms &amp; Hải quan</h4><ul>{li}</ul>")
    return sanitize_agent_html("".join(parts))


def _render_customs_draft_html(res: Dict[str, Any], case_id: str) -> str:
    items = [it for it in (res.get("items") or []) if isinstance(it, dict)]
    parts = [
        f"<p><strong>Bản nháp chuẩn hóa mô tả khai báo VNACCS ({html.escape(case_id)}):</strong> "
        "Chỉ mang tính tham khảo, chuyên viên kiểm tra trước khi nhập tờ khai.</p>"
    ]
    blocks: List[str] = []
    for it in items[:15]:
        name = html.escape(str(it.get("commercial_name") or it.get("item_code") or "Mặt hàng"))
        vi = html.escape(str(it.get("standardized_description_vi") or ""))
        en = html.escape(str(it.get("standardized_description_en") or ""))
        missing = [str(m) for m in (it.get("missing_attributes") or []) if str(m or "").strip()]
        flags = [str(f) for f in (it.get("specialized_inspection_flags") or []) if str(f or "").strip()]
        sub = f"<li><strong>{name}</strong><br/>Mô tả VNACCS: <code>{vi}</code>"
        if en:
            sub += f"<br/>EN: {en}"
        if missing:
            sub += f"<br/>Thông số cần bổ sung: {html.escape(', '.join(missing))}"
        if flags:
            sub += f"<br/>Lưu ý kiểm tra chuyên ngành: {html.escape('; '.join(flags))}"
        sub += "</li>"
        blocks.append(sub)
    if blocks:
        parts.append(f"<ul>{''.join(blocks)}</ul>")
    if res.get("compliance_reminder"):
        parts.append(f"<p><em>{html.escape(str(res['compliance_reminder']))}</em></p>")
    return sanitize_agent_html("".join(parts))


def _map_role_department(role: str) -> str:
    r = str(role or "").lower()
    if "kho" in r or "warehouse" in r:
        return "Warehouse"
    if "hải quan" in r or "customs" in r:
        return "Customs"
    if "kế toán" in r or "accounting" in r:
        return "Accounting"
    if "mua" in r or "procurement" in r or "purchasing" in r:
        return "Procurement"
    if "quản lý" in r or "management" in r:
        return "Management"
    return "Logistics"


def _strip_html_text(raw: str, max_chars: int = 2500) -> str:
    cleaned = html.unescape(_HTML_TAG_RE.sub(" ", str(raw or "")))
    return " ".join(cleaned.split())[:max_chars]


def _dedupe_suggested_actions(actions: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
    seen = set()
    out: List[Dict[str, Any]] = []
    for act in actions:
        if not isinstance(act, dict):
            continue
        key = (
            str(act.get("kind") or ""),
            str(act.get("label") or ""),
            str(act.get("name") or act.get("action_title") or act.get("declaration_name") or ""),
        )
        if key in seen:
            continue
        seen.add(key)
        out.append(act)
        if len(out) >= limit:
            break
    return out


def _dedupe_sources(sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    out: List[Dict[str, Any]] = []
    for src in sources:
        if not isinstance(src, dict):
            continue
        key = str(src.get("id") or src.get("title") or "")
        if key in seen:
            continue
        seen.add(key)
        out.append(src)
    return out


def _tracking_outcome(res: Dict[str, Any], *, case_id: str, shipment_name: str) -> Dict[str, Any]:
    if not res.get("ok") or not res.get("analysis_html"):
        return {"handled": False, "reason": res.get("error") or "tracking_agent không khả dụng"}
    suggested: List[Dict[str, Any]] = [
        {
            "kind": "new_action",
            "label": f"Soạn việc: {str(a.get('title') or '')[:60]}",
            "case_id": case_id,
            "action_title": str(a.get("title") or "")[:140],
            "department": _map_role_department(str(a.get("owner_role") or "")),
            "priority": (
                a.get("priority")
                if a.get("priority") in ("Low", "Medium", "High", "Urgent")
                else (a.get("urgency") if a.get("urgency") in ("Low", "Medium", "High", "Urgent") else "Medium")
            ),
            "notes": str(a.get("rationale") or "")[:1000],
        }
        for a in (res.get("recommended_actions") or [])[:4]
        if isinstance(a, dict) and a.get("title")
    ]
    suggested.append(
        {
            "kind": "open_form",
            "label": f"Mở vận đơn {shipment_name}",
            "doctype": "Shipment Tracking",
            "name": shipment_name,
        }
    )
    answer_html = _render_tracking_html(res, shipment_name)
    pred = res.get("predictive_delay") or {}
    guard = res.get("free_time_guardian") or {}
    report = {
        "agent": "tracking_agent",
        "label_vi": SPECIALIST_LABELS_VI["tracking_agent"],
        "summary": str(res.get("risk_summary") or guard.get("message") or ""),
        "analysis_text": _strip_html_text(answer_html),
        "key_findings": {
            "shipment": shipment_name,
            "predicted_delay_days": pred.get("predicted_delay_days", 0),
            "risk_level": pred.get("risk_level") or "Low",
            "free_time_status": guard.get("message") or "",
        },
        "recommended_actions": list(res.get("recommended_actions") or [])[:5],
        "partner_message_draft": str(res.get("partner_message_draft") or "").strip(),
    }
    return {
        "handled": True,
        "agent_used": "tracking_agent",
        "label_vi": SPECIALIST_LABELS_VI["tracking_agent"],
        "answer_html": answer_html,
        "report": report,
        "meta": res.get("meta") or {},
        "suggested_actions": suggested,
        "sources": [
            {
                "id": f"trk-{shipment_name}",
                "title": f"Shipment Tracking {shipment_name}",
                "snippet": str(res.get("risk_summary") or guard.get("message") or ""),
            }
        ],
        "thinking_note": f"Đã điều phối tới chuyên gia Vận tải & DEM/DET (tracking_agent) cho {shipment_name}.",
    }


def _business_outcome(
    res: Dict[str, Any],
    *,
    specialist: str,
    task: str,
    case_id: str,
) -> Dict[str, Any]:
    ba = res.get("business_analysis") or {}
    if not res.get("success") or not ba.get("ai_available"):
        return {"handled": False, "reason": ba.get("error") or f"{specialist} chưa khả dụng"}
    answer_html = _render_business_html(res, task)
    label_vi = SPECIALIST_LABELS_VI.get(specialist, specialist)
    actions = list(ba.get("actions") or [])
    report = {
        "agent": specialist,
        "label_vi": label_vi,
        "analysis_text": _strip_html_text(answer_html),
        "recommended_actions": [
            a for a in actions if isinstance(a, dict) and not str(a.get("id") or "").startswith("nav:")
        ][:6],
    }
    return {
        "handled": True,
        "agent_used": specialist,
        "label_vi": label_vi,
        "answer_html": answer_html,
        "report": report,
        "meta": ba.get("meta") or {},
        "business_analysis": {
            "analysis_id": ba.get("analysis_id"),
            "case_id": case_id,
            "task": task,
            "label_vi": label_vi,
            "actions": actions,
        },
        "sources": [
            {
                "id": f"biz-{task}-{case_id}",
                "title": f"Trade Case {case_id} ({label_vi})",
                "snippet": f"Phân tích chuyên sâu nghiệp vụ {label_vi}.",
            }
        ],
        "thinking_note": f"Đã điều phối tới chuyên gia nghiệp vụ ({specialist}) cho hồ sơ {case_id}.",
    }


def _document_outcome(res: Dict[str, Any], *, case_id: str) -> Dict[str, Any]:
    if not res.get("ok") or not res.get("summary_html"):
        return {"handled": False, "reason": res.get("error") or "document_agent không khả dụng"}
    recs = [r for r in (res.get("missing_or_recommended") or []) if isinstance(r, dict)]
    suggested_doc: List[Dict[str, Any]] = [
        {
            "kind": "open_doc_checklist",
            "label": "Chọn & thêm chứng từ vào Checklist",
            "case_id": case_id,
        }
    ]
    if recs:
        missing_str = "; ".join(f"{r.get('document_code') or ''}: {r.get('document_name') or ''}".strip() for r in recs[:6])
        suggested_doc.append(
            {
                "kind": "new_action",
                "label": "Soạn việc yêu cầu NCC bổ sung",
                "case_id": case_id,
                "action_title": f"Yêu cầu NCC / Đối tác bổ sung chứng từ ({case_id})"[:140],
                "department": "Procurement",
                "priority": "High" if any(str(r.get("priority") or "").lower() == "mandatory" for r in recs) else "Medium",
                "notes": f"Chứng từ cần bổ sung/kiểm tra: {missing_str}"[:1000],
            }
        )
    answer_html = _render_document_checklist_html(res, case_id)
    report = {
        "agent": "document_agent",
        "label_vi": SPECIALIST_LABELS_VI["document_agent"],
        "analysis_text": _strip_html_text(answer_html),
        "missing_or_recommended": recs[:10],
    }
    return {
        "handled": True,
        "agent_used": "document_agent",
        "label_vi": SPECIALIST_LABELS_VI["document_agent"],
        "answer_html": answer_html,
        "report": report,
        "meta": res.get("meta") or {},
        "suggested_actions": suggested_doc,
        "sources": [
            {
                "id": f"doc-{case_id}",
                "title": f"Checklist Chứng từ {case_id}",
                "snippet": f"Rà soát {len(recs)} mục chứng từ theo Incoterms.",
            }
        ],
        "thinking_note": f"Đã điều phối tới chuyên gia Chứng từ & Incoterms (document_agent) cho hồ sơ {case_id}.",
    }


def _customs_outcome(res: Dict[str, Any], *, case_id: str, decl_name: Optional[str]) -> Dict[str, Any]:
    if not res.get("ok") or not res.get("items"):
        return {"handled": False, "reason": res.get("error") or "customs_drafter không khả dụng"}
    resolved_decl = decl_name or res.get("declaration_name") or ""
    suggested_cus: List[Dict[str, Any]] = [
        {
            "kind": "open_customs_draft",
            "label": "Xem Diff & Áp dụng VNACCS vào Tờ khai",
            "case_id": case_id,
            "declaration_name": resolved_decl,
        }
    ]
    if resolved_decl:
        suggested_cus.append(
            {
                "kind": "open_form",
                "label": f"Mở Tờ khai {resolved_decl}",
                "doctype": "Customs Declaration",
                "name": resolved_decl,
            }
        )
    answer_html = _render_customs_draft_html(res, case_id)
    report = {
        "agent": "customs_drafter",
        "label_vi": SPECIALIST_LABELS_VI["customs_drafter"],
        "analysis_text": _strip_html_text(answer_html),
        "items": list(res.get("items") or [])[:8],
    }
    return {
        "handled": True,
        "agent_used": "customs_drafter",
        "label_vi": SPECIALIST_LABELS_VI["customs_drafter"],
        "answer_html": answer_html,
        "report": report,
        "meta": res.get("meta") or {},
        "suggested_actions": suggested_cus,
        "sources": [
            {
                "id": f"cus-draft-{case_id}",
                "title": f"Mô tả khai báo VNACCS ({resolved_decl or case_id})",
                "snippet": f"Chuẩn hóa {len(res.get('items') or [])} dòng hàng.",
            }
        ],
        "thinking_note": f"Đã điều phối tới chuyên gia soạn mô tả VNACCS (customs_drafter) cho hồ sơ {case_id}.",
    }


def _case_outcome(res: Dict[str, Any], *, case_id: str) -> Dict[str, Any]:
    summary = str((res or {}).get("summary") or "").strip()
    if not summary:
        return {"handled": False, "reason": "Không tạo được tóm tắt nhanh hồ sơ."}
    answer_html = sanitize_agent_html(
        f"<h4>Tóm tắt Điều hành Hồ sơ {html.escape(case_id)}</h4><p>{html.escape(summary)}</p>"
    )
    report = {
        "agent": "case_agent",
        "label_vi": SPECIALIST_LABELS_VI["case_agent"],
        "summary": summary,
        "analysis_text": summary,
    }
    return {
        "handled": True,
        "agent_used": "case_agent",
        "label_vi": SPECIALIST_LABELS_VI["case_agent"],
        "answer_html": answer_html,
        "report": report,
        "meta": (res or {}).get("meta") or {},
        "suggested_actions": [],
        "sources": [
            {
                "id": f"case-digest-{case_id}",
                "title": f"Executive Digest {case_id}",
                "snippet": summary[:160],
            }
        ],
        "thinking_note": f"Đã điều phối tới chuyên gia tổng hợp hồ sơ (case_agent) cho {case_id}.",
    }


def prepare_specialist_jobs(
    specialists: List[str],
    *,
    case_id: str,
    query: str,
    attachments: Optional[List[Dict[str, Any]]] = None,
    deps: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, str]]]:
    """Phase 1 (Main Thread ONLY): Read MariaDB + verify RBAC and build pure-HTTP worker jobs."""
    if not specialists or not case_id:
        return [], []

    d = dict(deps or {})
    jobs: List[Dict[str, Any]] = []
    skipped: List[Dict[str, str]] = []

    for specialist in specialists:
        try:
            if specialist == "tracking_agent":
                ship_resolver = d.get("resolve_shipment") or _resolve_shipment_for_case
                shipment_name = ship_resolver(case_id, attachments)
                if not shipment_name:
                    skipped.append({"agent": specialist, "reason": f"Chưa có vận đơn Tracking cho hồ sơ {case_id}"})
                    continue

                custom_full = d.get("analyze_shipment_risk_ai")
                if custom_full is not None:
                    jobs.append(
                        {
                            "agent": "tracking_agent",
                            "mode": "full",
                            "shipment_name": shipment_name,
                            "run_http": lambda fn=custom_full, sn=shipment_name: fn(sn),
                        }
                    )
                    continue

                if frappe and getattr(frappe, "db", None):
                    if hasattr(frappe, "has_permission") and not frappe.has_permission("Shipment Tracking", "read", shipment_name):
                        skipped.append({"agent": specialist, "reason": f"Không có quyền xem vận đơn {shipment_name}"})
                        continue
                    doc = frappe.get_doc("Shipment Tracking", shipment_name)
                    s_dict = doc.as_dict()
                else:
                    s_dict = {"name": shipment_name, "trade_case": case_id}

                from logistics_wizard.predictive_guardian import (
                    _safe_case_readiness_context,
                    evaluate_free_time_guardian,
                    predict_shipment_delay,
                )

                case_ctx = _safe_case_readiness_context(str(s_dict.get("trade_case") or case_id))
                pred = predict_shipment_delay(s_dict)
                guard = evaluate_free_time_guardian(
                    s_dict,
                    clearance_status="CLEARED" if case_ctx.get("customs_cleared") else None,
                )
                facts = {
                    "shipment": {
                        "name": s_dict.get("name") or shipment_name,
                        "trade_case": s_dict.get("trade_case") or case_id,
                        "flow_type": s_dict.get("flow_type"),
                        "carrier": s_dict.get("carrier"),
                        "shipping_method": s_dict.get("shipping_method"),
                        "status": s_dict.get("status"),
                        "vessel_name": s_dict.get("vessel_name"),
                        "flight_number": s_dict.get("flight_number"),
                        "origin_port": s_dict.get("origin_port"),
                        "destination_port": s_dict.get("destination_port"),
                        "etd": str(s_dict.get("etd") or ""),
                        "atd": str(s_dict.get("atd") or ""),
                        "eta": str(s_dict.get("eta") or ""),
                        "ata": str(s_dict.get("ata") or ""),
                        "delay_days": s_dict.get("delay_days") or 0,
                        "free_days_dem": s_dict.get("free_days_dem"),
                        "free_days_det": s_dict.get("free_days_det"),
                    },
                    "predictive_delay": pred,
                    "free_time_guardian": guard,
                    "trade_case": case_ctx,
                }
                http_fn = d.get("analyze_tracking_risk")
                if http_fn is None:
                    from .agent_client import analyze_tracking_risk

                    http_fn = analyze_tracking_risk
                jobs.append(
                    {
                        "agent": "tracking_agent",
                        "mode": "http",
                        "shipment_name": shipment_name,
                        "predictive_delay": pred,
                        "free_time_guardian": guard,
                        "run_http": lambda fn=http_fn, f=facts: fn(f),
                    }
                )

            elif specialist in ("costing_agent", "warehouse_agent", "exception_agent"):
                task_map = {
                    "costing_agent": "cost",
                    "warehouse_agent": "warehouse",
                    "exception_agent": "exception",
                }
                task = task_map[specialist]
                custom_full = d.get("business_analyze")
                if custom_full is not None:
                    jobs.append(
                        {
                            "agent": specialist,
                            "mode": "full",
                            "task": task,
                            "run_http": lambda fn=custom_full, cid=case_id, t=task: fn(case_id=cid, task=t),
                        }
                    )
                    continue

                from . import business_tasks
                from .agent_client import analyze_business_task

                ctx_fn = d.get("business_context") or business_tasks.context
                facts, _ = ctx_fn(case_id, task)
                constraints = business_tasks._build_constraints(facts)
                case_status = str(facts.get("status") or "Active")
                http_fn = d.get("analyze_business_task") or analyze_business_task
                jobs.append(
                    {
                        "agent": specialist,
                        "mode": "http",
                        "task": task,
                        "facts": facts,
                        "run_http": lambda fn=http_fn, t=task, cs=case_status, ef=facts, co=constraints: fn(
                            task=t, case_status=cs, erp_facts=ef, constraints=co
                        ),
                    }
                )

            elif specialist == "document_agent":
                custom_full = d.get("advise_case_document_checklist_ai")
                if custom_full is not None:
                    jobs.append(
                        {
                            "agent": "document_agent",
                            "mode": "full",
                            "run_http": lambda fn=custom_full, cid=case_id: fn(cid),
                        }
                    )
                    continue

                from logistics_wizard.document_engine.api import _fetch_case_documents
                from .agent_client import advise_document_checklist

                if frappe and getattr(frappe, "db", None):
                    if hasattr(frappe, "has_permission") and not frappe.has_permission("Trade Case", "read", case_id):
                        skipped.append({"agent": specialist, "reason": f"Không có quyền xem Trade Case {case_id}"})
                        continue
                    case_doc = frappe.get_doc("Trade Case", case_id)
                    docs = _fetch_case_documents(case_id)
                    doc_facts = {
                        "case_id": case_id,
                        "trade_type": getattr(case_doc, "trade_type", ""),
                        "incoterm": getattr(case_doc, "incoterm", ""),
                        "shipping_mode": getattr(case_doc, "shipping_mode", "") or getattr(case_doc, "mode", ""),
                        "origin_country": getattr(case_doc, "origin_country", ""),
                        "destination_country": getattr(case_doc, "destination_country", ""),
                        "existing_documents": [
                            {
                                "document_code": r.get("document_code"),
                                "document_name": r.get("document_name"),
                                "status": r.get("status"),
                                "is_mandatory": r.get("is_mandatory"),
                            }
                            for r in docs
                        ],
                    }
                else:
                    doc_facts = {"case_id": case_id, "existing_documents": _fetch_case_documents(case_id)}

                http_fn = d.get("advise_document_checklist") or advise_document_checklist
                jobs.append(
                    {
                        "agent": "document_agent",
                        "mode": "http",
                        "run_http": lambda fn=http_fn, f=doc_facts: fn(f),
                    }
                )

            elif specialist == "customs_drafter":
                decl_resolver = d.get("resolve_customs") or _resolve_customs_for_case
                decl_name = decl_resolver(case_id, attachments)
                custom_full = d.get("draft_customs_item_description_ai")
                if custom_full is not None:
                    jobs.append(
                        {
                            "agent": "customs_drafter",
                            "mode": "full",
                            "decl_name": decl_name,
                            "run_http": lambda fn=custom_full, dn=decl_name, cid=case_id: fn(declaration_name=dn, case_id=cid),
                        }
                    )
                    continue

                from .agent_client import draft_customs_descriptions

                target_items: List[Dict[str, Any]] = []
                eff_trade_type = "Import"
                workflow_status = "Preparing"
                docstatus_val = 0

                if decl_name and frappe and getattr(frappe, "db", None):
                    if hasattr(frappe, "has_permission") and not frappe.has_permission("Customs Declaration", "read", decl_name):
                        skipped.append({"agent": specialist, "reason": f"Không có quyền xem Tờ khai {decl_name}"})
                        continue
                    decl_doc = frappe.get_doc("Customs Declaration", decl_name)
                    eff_trade_type = str(getattr(decl_doc, "trade_type", "Import") or "Import")
                    workflow_status = str(getattr(decl_doc, "workflow_status", "Preparing") or "Preparing")
                    docstatus_val = int(getattr(decl_doc, "docstatus", 0) or 0)
                    target_items = [
                        {
                            "item_code": getattr(row, "item_code", ""),
                            "item_name": getattr(row, "item_name", ""),
                            "description": getattr(row, "description", ""),
                            "suggested_hs_code": getattr(row, "approved_hs_code", "") or getattr(row, "suggested_hs_code", ""),
                        }
                        for row in (getattr(decl_doc, "items", None) or [])
                    ]
                else:
                    ctx_fn = d.get("collect_erp_context")
                    if ctx_fn is None:
                        from .erp_tools import collect_erp_context

                        ctx_fn = collect_erp_context
                    erp_facts, _ = ctx_fn(case_id, include_items=True, include_digest=False)
                    target_items = list(erp_facts.get("items") or [])
                    eff_trade_type = str(erp_facts.get("trade_type") or "Import")

                if not target_items:
                    skipped.append({"agent": specialist, "reason": f"Hồ sơ {case_id} chưa có tờ khai hoặc danh sách mặt hàng."})
                    continue

                http_fn = d.get("draft_customs_descriptions") or draft_customs_descriptions
                jobs.append(
                    {
                        "agent": "customs_drafter",
                        "mode": "http",
                        "decl_name": decl_name,
                        "workflow_status": workflow_status,
                        "docstatus_val": docstatus_val,
                        "run_http": lambda fn=http_fn, it=target_items, tt=eff_trade_type: fn(it, trade_type=tt),
                    }
                )

            elif specialist == "case_agent":
                ov_fn = d.get("get_overview")
                if ov_fn is None:
                    from logistics_wizard.api import get_trade_case_overview_data

                    ov_fn = lambda cid: get_trade_case_overview_data(case_id=cid, include_ai_digest=False)
                overview = ov_fn(case_id) or {}
                if not overview:
                    skipped.append({"agent": specialist, "reason": f"Không đọc được tổng quan hồ sơ {case_id}"})
                    continue
                dig_fn = d.get("generate_case_digest") or generate_case_digest
                jobs.append(
                    {
                        "agent": "case_agent",
                        "mode": "http",
                        "run_http": lambda fn=dig_fn, ov=overview: fn(ov),
                    }
                )
            else:
                skipped.append({"agent": specialist, "reason": f"Unsupported specialist: {specialist}"})
        except Exception as exc:
            logger.warning("Prepare specialist '%s' skipped (%s)", specialist, exc)
            skipped.append({"agent": specialist, "reason": str(exc)})

    return jobs, skipped


def execute_specialist_jobs_parallel(
    jobs: List[Dict[str, Any]],
    *,
    max_workers: int = 3,
    per_job_timeout_s: float = 38.0,
) -> List[Dict[str, Any]]:
    """Phase 2 (Worker Threads): Execute pure-HTTP AI calls concurrently with zero Frappe DB access."""
    if not jobs:
        return []

    def _run_one(job: Dict[str, Any]) -> Dict[str, Any]:
        started = time.perf_counter()
        try:
            raw = job["run_http"]() or {}
            return {
                **job,
                "raw_result": raw,
                "exec_ok": True,
                "error": "",
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
            }
        except Exception as exc:
            return {
                **job,
                "raw_result": {},
                "exec_ok": False,
                "error": str(exc),
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
            }

    if len(jobs) == 1:
        return [_run_one(jobs[0])]

    workers = max(1, min(int(max_workers or 3), len(jobs)))
    results: List[Dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        future_map = [(job, pool.submit(_run_one, job)) for job in jobs]
        for job, fut in future_map:
            try:
                results.append(fut.result(timeout=per_job_timeout_s))
            except Exception as exc:
                results.append(
                    {
                        **job,
                        "raw_result": {},
                        "exec_ok": False,
                        "error": f"Timeout/error ({exc})",
                        "elapsed_ms": round(per_job_timeout_s * 1000, 1),
                    }
                )
    return results


def finalize_specialist_results(
    executed_jobs: List[Dict[str, Any]],
    *,
    case_id: str,
    deps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Phase 3 (Main Thread ONLY): Apply RBAC filtering, cache business analyses, and collect reports/actions."""
    d = dict(deps or {})
    succeeded_agents: List[str] = []
    specialist_reports: List[Dict[str, Any]] = []
    rendered_sections: List[Tuple[str, str]] = []
    sources: List[Dict[str, Any]] = []
    suggested_actions: List[Dict[str, Any]] = []
    business_analyses: List[Dict[str, Any]] = []
    timing_notes: List[str] = []
    outcomes: List[Dict[str, Any]] = []

    for job in executed_jobs or []:
        agent = str(job.get("agent") or "")
        elapsed_ms = job.get("elapsed_ms", 0)
        if not job.get("exec_ok"):
            timing_notes.append(f"{agent}: lỗi thực thi ({job.get('error')})")
            continue

        raw = job.get("raw_result") or {}
        mode = job.get("mode") or "http"
        try:
            if agent == "tracking_agent":
                if mode == "full":
                    outcome = _tracking_outcome(raw, case_id=case_id, shipment_name=str(job.get("shipment_name") or ""))
                else:
                    merged = {
                        "ok": bool(raw.get("ok") and raw.get("analysis_html")),
                        "shipment": job.get("shipment_name"),
                        "trade_case": case_id,
                        "predictive_delay": job.get("predictive_delay") or {},
                        "free_time_guardian": job.get("free_time_guardian") or {},
                        "risk_summary": raw.get("risk_summary") or "",
                        "analysis_html": raw.get("analysis_html") or "",
                        "recommended_actions": raw.get("recommended_actions") or [],
                        "partner_message_draft": raw.get("partner_message_draft") or "",
                        "meta": raw.get("meta") or {},
                        "error": raw.get("error") or "",
                    }
                    outcome = _tracking_outcome(merged, case_id=case_id, shipment_name=str(job.get("shipment_name") or ""))
            elif agent in ("costing_agent", "warehouse_agent", "exception_agent"):
                task = str(job.get("task") or "cost")
                if mode == "full":
                    outcome = _business_outcome(raw, specialist=agent, task=task, case_id=case_id)
                else:
                    from . import business_tasks

                    fin_fn = d.get("business_finish") or business_tasks.finish
                    finished = fin_fn(raw, job["facts"], task)
                    wrapped = {
                        "success": True,
                        "case_id": case_id,
                        "task": task,
                        "answer": finished["answer"],
                        "business_analysis": finished,
                    }
                    outcome = _business_outcome(wrapped, specialist=agent, task=task, case_id=case_id)
            elif agent == "document_agent":
                outcome = _document_outcome(raw, case_id=case_id)
            elif agent == "customs_drafter":
                if mode == "http" and job.get("decl_name") and isinstance(raw, dict):
                    raw = dict(raw)
                    raw.setdefault("declaration_name", job["decl_name"])
                outcome = _customs_outcome(raw, case_id=case_id, decl_name=job.get("decl_name"))
            elif agent == "case_agent":
                outcome = _case_outcome(raw, case_id=case_id)
            else:
                outcome = {"handled": False, "reason": f"Unsupported specialist: {agent}"}
        except Exception as exc:
            logger.warning("Finalize specialist '%s' failed cleanly (%s)", agent, exc)
            timing_notes.append(f"{agent}: hậu kiểm lỗi ({exc})")
            continue

        if not outcome.get("handled"):
            timing_notes.append(f"{agent}: bỏ qua ({outcome.get('reason') or 'không có dữ liệu'})")
            continue

        succeeded_agents.append(agent)
        outcomes.append(outcome)
        label_vi = str(outcome.get("label_vi") or SPECIALIST_LABELS_VI.get(agent, agent))
        if outcome.get("report"):
            specialist_reports.append(outcome["report"])
        if outcome.get("answer_html"):
            rendered_sections.append((label_vi, outcome["answer_html"]))
        sources.extend(outcome.get("sources") or [])
        suggested_actions.extend(outcome.get("suggested_actions") or [])
        if outcome.get("business_analysis"):
            business_analyses.append(outcome["business_analysis"])
        timing_notes.append(f"{agent} ({label_vi}): xong trong {elapsed_ms}ms")

    return {
        "succeeded_agents": succeeded_agents,
        "specialist_reports": specialist_reports,
        "rendered_sections": rendered_sections,
        "sources": _dedupe_sources(sources),
        "suggested_actions": _dedupe_suggested_actions(suggested_actions),
        "business_analyses": business_analyses,
        "timing_notes": timing_notes,
        "outcomes": outcomes,
    }


def render_multi_specialist_fallback_html(rendered_sections: List[Tuple[str, str]]) -> str:
    """Deterministic HTML fallback combining rendered specialist sections when orchestrator synthesis fails."""
    blocks: List[str] = []
    for label_vi, sec_html in rendered_sections or []:
        if not sec_html:
            continue
        blocks.append(f"<h3>{html.escape(str(label_vi))}</h3>{sec_html}")
    return sanitize_agent_html("<hr/>".join(blocks))


def dispatch_specialist_agent(
    specialist: str,
    *,
    case_id: str,
    query: str,
    attachments: Optional[List[Dict[str, Any]]] = None,
    deps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Dispatch single-case Chat question to a single specialist adapter (zero mutation)."""
    if not specialist or not case_id:
        return {"handled": False, "reason": "Missing specialist or case_id"}

    jobs, skipped = prepare_specialist_jobs(
        [specialist],
        case_id=case_id,
        query=query,
        attachments=attachments,
        deps=deps,
    )
    if not jobs:
        reason = skipped[0]["reason"] if skipped else f"Không chuẩn bị được dữ liệu cho {specialist}"
        return {"handled": False, "reason": reason}

    executed = execute_specialist_jobs_parallel(jobs, max_workers=1)
    fin = finalize_specialist_results(executed, case_id=case_id, deps=deps)
    if not fin["outcomes"]:
        reason = "; ".join(fin["timing_notes"]) if fin["timing_notes"] else f"{specialist} không khả dụng"
        return {"handled": False, "reason": reason}

    out = dict(fin["outcomes"][0])
    out["agents_used"] = list(fin["succeeded_agents"])
    out["business_analyses"] = list(fin["business_analyses"])
    return out


def dispatch_multi_specialists(
    specialists: List[str],
    *,
    case_id: str,
    query: str,
    attachments: Optional[List[Dict[str, Any]]] = None,
    sliding_window: Optional[List[Dict[str, str]]] = None,
    deps: Optional[Dict[str, Any]] = None,
    on_before_synthesis: Optional[Callable[[List[str]], None]] = None,
) -> Dict[str, Any]:
    """Run 3-phase multi-specialist fan-out and synthesize unified Vietnamese executive report."""
    if not specialists or not case_id:
        return {"handled": False, "reason": "Missing specialists or case_id"}

    jobs, skipped = prepare_specialist_jobs(
        specialists,
        case_id=case_id,
        query=query,
        attachments=attachments,
        deps=deps,
    )
    skip_notes = [f"{s['agent']}: bỏ qua ({s['reason']})" for s in skipped]
    if not jobs:
        return {"handled": False, "reason": "; ".join(skip_notes) or "Không có chuyên gia khả dụng", "thinking_notes": skip_notes}

    executed = execute_specialist_jobs_parallel(jobs, max_workers=min(3, len(jobs)))
    fin = finalize_specialist_results(executed, case_id=case_id, deps=deps)
    all_notes = [*skip_notes, *fin["timing_notes"]]

    succeeded = fin["succeeded_agents"]
    if not succeeded:
        return {"handled": False, "reason": "; ".join(all_notes) or "Các chuyên gia không trả kết quả", "thinking_notes": all_notes}

    # Shortcut: if only 1 specialist actually produced a valid answer, return it directly without extra synthesis
    if len(succeeded) == 1:
        out = dict(fin["outcomes"][0])
        out["agents_used"] = list(succeeded)
        out["business_analyses"] = list(fin["business_analyses"])
        out["thinking_notes"] = all_notes
        return out

    if on_before_synthesis is not None:
        try:
            on_before_synthesis(succeeded)
        except Exception:
            pass

    d = dict(deps or {})
    synth_fn = d.get("synthesize_chat") or synthesize_chat
    llm_res = synth_fn(
        branch="MULTI_AGENT",
        query=query,
        specialist_reports=fin["specialist_reports"],
        sliding_window=sliding_window,
    )
    if llm_res and llm_res.get("ok") and llm_res.get("content_html"):
        answer_html = llm_res["content_html"]
        meta = llm_res.get("meta") or {}
        all_notes.append(f"Orchestrator (MULTI_AGENT): đã tổng hợp {len(succeeded)} báo cáo chuyên gia.")
    else:
        answer_html = render_multi_specialist_fallback_html(fin["rendered_sections"])
        first_meta = fin["outcomes"][0].get("meta") if fin["outcomes"] else {}
        meta = first_meta or {}
        all_notes.append("Orchestrator (MULTI_AGENT): tổng hợp LLM lỗi, dùng chế độ ghép báo cáo chuyên gia an toàn.")

    bas = list(fin["business_analyses"])
    return {
        "handled": True,
        "agent_used": "orchestrator",
        "agents_used": succeeded,
        "answer_html": answer_html,
        "meta": meta,
        "business_analysis": bas[0] if bas else None,
        "business_analyses": bas,
        "suggested_actions": list(fin["suggested_actions"]),
        "sources": list(fin["sources"]),
        "thinking_notes": all_notes,
    }
