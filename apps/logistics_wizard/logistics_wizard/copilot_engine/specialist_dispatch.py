"""Copilot Specialist Dispatch: route single-case chat questions to domain specialist agents."""

from __future__ import annotations

import html
import logging
import re
from typing import Any, Dict, List, Optional

try:
    import frappe
except ImportError:
    frappe = None

from .agent_client import generate_case_digest, sanitize_agent_html

logger = logging.getLogger("logistics_wizard.copilot.specialist_dispatch")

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
    r"\b(?:checklist\s*chứng\s*từ|thiếu\s*chứng\s*từ|cần\s*chứng\s*từ\s*gì|"
    r"rà\s*soát\s*chứng\s*từ|c/o\s*theo\s*incoterm|kiểm\s*tra\s*bộ\s*chứng\s*từ|"
    r"tư\s*vấn\s*chứng\s*từ)\b",
    re.IGNORECASE,
)
_COSTING_INTENT_RE = re.compile(
    r"\b(?:phân\s*tích\s*chi\s*phí|phân\s*bổ\s*lcv|phương\s*án\s*phân\s*bổ|"
    r"biến\s*động\s*chi\s*phí|đề\s*xuất\s*phân\s*bổ)\b",
    re.IGNORECASE,
)
_LANDED_COST_RE = re.compile(r"\b(?:landed\s*cost|lcv|vas\s*02|giá\s*vốn)\b", re.IGNORECASE)
_ANALYZE_VERB_RE = re.compile(r"\b(?:phân\s*tích|đánh\s*giá|đề\s*xuất|kiểm\s*tra|tư\s*vấn)\b", re.IGNORECASE)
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


def should_override_hybrid_for_specialist(query: str, specialist: Optional[str]) -> bool:
    """Return True when a pure ERP specialist task should run directly instead of HYBRID_ERP_RAG."""
    if not specialist:
        return False
    return _RAG_LEGAL_OVERRIDE_RE.search(query or "") is None


def select_specialist_agent(
    query: str,
    sub_tools: Optional[Dict[str, Any]] = None,
    attachments: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """Select a focused single-case specialist agent, or return None for unified ERP synthesis."""
    q = (query or "").strip()
    if not q:
        return None
    st = dict(sub_tools or {})
    atts = list(attachments or [])

    matches: List[str] = []

    has_tracking_att = any(isinstance(a, dict) and a.get("type") == "shipment" for a in atts)
    if _TRACKING_INTENT_RE.search(q) or (
        (bool(st.get("need_tracking")) or has_tracking_att)
        and not st.get("need_costing")
        and not st.get("need_warehouse")
        and not st.get("need_exceptions")
        and not st.get("need_docs_customs")
        and _TRACKING_RISK_RE.search(q)
    ):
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
    if len(unique_matches) != 1:
        # Multi-domain or ambiguous questions stay on orchestrator unified synthesis
        return None
    return unique_matches[0]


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


def dispatch_specialist_agent(
    specialist: str,
    *,
    case_id: str,
    query: str,
    attachments: Optional[List[Dict[str, Any]]] = None,
    deps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Dispatch single-case Chat question to the appropriate specialist adapter (zero mutation)."""
    if not specialist or not case_id:
        return {"handled": False, "reason": "Missing specialist or case_id"}

    d = dict(deps or {})
    try:
        if specialist == "tracking_agent":
            ship_resolver = d.get("resolve_shipment") or _resolve_shipment_for_case
            shipment_name = ship_resolver(case_id, attachments)
            if not shipment_name:
                return {"handled": False, "reason": f"Chưa có vận đơn Tracking cho hồ sơ {case_id}"}
            fn = d.get("analyze_shipment_risk_ai")
            if fn is None:
                from logistics_wizard.predictive_guardian import analyze_shipment_risk_ai

                fn = analyze_shipment_risk_ai
            res = fn(shipment_name) or {}
            if not res.get("ok") or not res.get("analysis_html"):
                return {"handled": False, "reason": res.get("error") or "tracking_agent không khả dụng"}
            suggested: List[Dict[str, Any]] = [
                {
                    "kind": "new_action",
                    "label": f"Soạn việc: {str(a.get('title') or '')[:60]}",
                    "case_id": case_id,
                    "action_title": str(a.get("title") or "")[:140],
                    "department": _map_role_department(str(a.get("owner_role") or "")),
                    "priority": a.get("priority") if a.get("priority") in ("Low", "Medium", "High", "Urgent") else (a.get("urgency") if a.get("urgency") in ("Low", "Medium", "High", "Urgent") else "Medium"),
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
            return {
                "handled": True,
                "agent_used": "tracking_agent",
                "answer_html": _render_tracking_html(res, shipment_name),
                "meta": res.get("meta") or {},
                "suggested_actions": suggested,
                "sources": [
                    {
                        "id": f"trk-{shipment_name}",
                        "title": f"Shipment Tracking {shipment_name}",
                        "snippet": str(res.get("risk_summary") or ""),
                    }
                ],
                "thinking_note": f"Đã điều phối tới chuyên gia Vận tải & DEM/DET (tracking_agent) cho {shipment_name}.",
            }

        if specialist in ("costing_agent", "warehouse_agent", "exception_agent"):
            task_map = {
                "costing_agent": "cost",
                "warehouse_agent": "warehouse",
                "exception_agent": "exception",
            }
            task = task_map[specialist]
            fn = d.get("business_analyze")
            if fn is None:
                from .business_tasks import analyze as business_analyze

                fn = business_analyze
            res = fn(case_id=case_id, task=task) or {}
            ba = res.get("business_analysis") or {}
            if not res.get("success") or not ba.get("ai_available"):
                return {"handled": False, "reason": ba.get("error") or f"{specialist} chưa khả dụng"}
            return {
                "handled": True,
                "agent_used": specialist,
                "answer_html": _render_business_html(res, task),
                "meta": ba.get("meta") or {},
                "business_analysis": {
                    "analysis_id": ba.get("analysis_id"),
                    "case_id": case_id,
                    "task": task,
                    "actions": list(ba.get("actions") or []),
                },
                "sources": [
                    {
                        "id": f"biz-{task}-{case_id}",
                        "title": f"Trade Case {case_id} ({task})",
                        "snippet": f"Phân tích chuyên sâu nghiệp vụ {task}.",
                    }
                ],
                "thinking_note": f"Đã điều phối tới chuyên gia nghiệp vụ ({specialist}) cho hồ sơ {case_id}.",
            }

        if specialist == "document_agent":
            fn = d.get("advise_case_document_checklist_ai")
            if fn is None:
                from logistics_wizard.document_engine.api import advise_case_document_checklist_ai

                fn = advise_case_document_checklist_ai
            res = fn(case_id) or {}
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
            return {
                "handled": True,
                "agent_used": "document_agent",
                "answer_html": _render_document_checklist_html(res, case_id),
                "meta": res.get("meta") or {},
                "suggested_actions": suggested_doc,
                "sources": [
                    {
                        "id": f"doc-{case_id}",
                        "title": f"Checklist Chứng từ {case_id}",
                        "snippet": f"Rà soát {len(res.get('missing_or_recommended') or [])} mục chứng từ theo Incoterms.",
                    }
                ],
                "thinking_note": f"Đã điều phối tới chuyên gia Chứng từ & Incoterms (document_agent) cho hồ sơ {case_id}.",
            }

        if specialist == "customs_drafter":
            decl_resolver = d.get("resolve_customs") or _resolve_customs_for_case
            decl_name = decl_resolver(case_id, attachments)
            fn = d.get("draft_customs_item_description_ai")
            if fn is None:
                from logistics_wizard.customs_engine.api import draft_customs_item_description_ai

                fn = draft_customs_item_description_ai

            if decl_name:
                res = fn(declaration_name=decl_name) or {}
            else:
                ctx_fn = d.get("collect_erp_context")
                if ctx_fn is None:
                    from .erp_tools import collect_erp_context

                    ctx_fn = collect_erp_context
                facts, _ = ctx_fn(case_id, include_items=True, include_digest=False)
                items = facts.get("items") or []
                if not items:
                    return {"handled": False, "reason": f"Hồ sơ {case_id} chưa có tờ khai hoặc danh sách mặt hàng."}
                res = fn(items=items, trade_type=str(facts.get("trade_type") or "Import")) or {}

            if not res.get("ok") or not res.get("items"):
                return {"handled": False, "reason": res.get("error") or "customs_drafter không khả dụng"}
            suggested_cus: List[Dict[str, Any]] = [
                {
                    "kind": "open_customs_draft",
                    "label": "Xem Diff & Áp dụng VNACCS vào Tờ khai",
                    "case_id": case_id,
                    "declaration_name": decl_name or res.get("declaration_name") or "",
                }
            ]
            if decl_name:
                suggested_cus.append(
                    {
                        "kind": "open_form",
                        "label": f"Mở Tờ khai {decl_name}",
                        "doctype": "Customs Declaration",
                        "name": decl_name,
                    }
                )
            return {
                "handled": True,
                "agent_used": "customs_drafter",
                "answer_html": _render_customs_draft_html(res, case_id),
                "meta": res.get("meta") or {},
                "suggested_actions": suggested_cus,
                "sources": [
                    {
                        "id": f"cus-draft-{case_id}",
                        "title": f"Mô tả khai báo VNACCS ({decl_name or case_id})",
                        "snippet": f"Chuẩn hóa {len(res.get('items') or [])} dòng hàng.",
                    }
                ],
                "thinking_note": f"Đã điều phối tới chuyên gia soạn mô tả VNACCS (customs_drafter) cho hồ sơ {case_id}.",
            }

        if specialist == "case_agent":
            ov_fn = d.get("get_overview")
            if ov_fn is None:
                from logistics_wizard.api import get_trade_case_overview_data

                ov_fn = lambda cid: get_trade_case_overview_data(case_id=cid, include_ai_digest=False)
            overview = ov_fn(case_id) or {}
            if not overview:
                return {"handled": False, "reason": f"Không đọc được tổng quan hồ sơ {case_id}"}
            dig_fn = d.get("generate_case_digest") or generate_case_digest
            res = dig_fn(overview) or {}
            summary = str(res.get("summary") or "").strip()
            if not summary:
                return {"handled": False, "reason": "Không tạo được tóm tắt nhanh hồ sơ."}
            answer_html = sanitize_agent_html(
                f"<h4>Tóm tắt Điều hành Hồ sơ {html.escape(case_id)}</h4><p>{html.escape(summary)}</p>"
            )
            return {
                "handled": True,
                "agent_used": "case_agent",
                "answer_html": answer_html,
                "meta": res.get("meta") or {},
                "sources": [
                    {
                        "id": f"case-digest-{case_id}",
                        "title": f"Executive Digest {case_id}",
                        "snippet": summary[:160],
                    }
                ],
                "thinking_note": f"Đã điều phối tới chuyên gia tổng hợp hồ sơ (case_agent) cho {case_id}.",
            }
    except Exception as exc:
        logger.warning("Specialist dispatch '%s' failed cleanly (%s); falling back to ERP synthesis.", specialist, exc)
        return {"handled": False, "reason": str(exc)}

    return {"handled": False, "reason": f"Unsupported specialist: {specialist}"}
