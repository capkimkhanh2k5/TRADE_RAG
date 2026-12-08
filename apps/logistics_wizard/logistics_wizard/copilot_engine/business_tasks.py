"""ERPNext adapter for M4–M6 Business AI; delegates inference to ai-agent-service (:8003)."""

from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, List, Optional

import frappe

from .agent_client import analyze_business_task, sanitize_agent_html
from .erp_tools import collect_erp_context

TASKS = {
    "cost": "Phân tích chênh lệch dự toán/thực tế, khoản chi cần rà soát và đề xuất cách phân bổ phù hợp dữ liệu nguồn.",
    "warehouse": "Phân tích kiểm đếm, đề xuất xử lý thiếu/hỏng và soạn nội dung xử lý chênh lệch; chỉ rõ phiếu kho, PR và công việc cần làm.",
    "exception": "Giải thích nguyên nhân có bằng chứng, ảnh hưởng, phòng ban và trình tự xử lý sự cố; soạn nội dung giao việc để người dùng xác nhận.",
}
RULES = {
    "By Value": "Theo giá trị",
    "By Quantity": "Theo số lượng",
    "By Weight": "Theo trọng lượng",
    "By Volume": "Theo thể tích",
}
TERMINAL_STATUSES = ("Closed", "Completed", "Cancelled")
VALID_PRIORITIES = ("Low", "Medium", "High", "Urgent")
CACHE_TTL_SECONDS = 900  # 15 minutes


def scoped_signature(facts: Dict[str, Any], task: str, document: Optional[str] = None) -> str:
    """Hash only task-relevant core fields to prevent false-positive stale errors."""
    core: Dict[str, Any] = {
        "case_id": facts.get("case_id"),
        "status": facts.get("status"),
        "trade_type": facts.get("trade_type"),
        "task": task,
        "document": document or "",
    }
    if task == "cost":
        costing = facts.get("costing") or {}
        core["available_allocation_rules"] = facts.get("available_allocation_rules") or []
        core["costing"] = {
            "cost_sheet_name": costing.get("cost_sheet_name"),
            "currency": costing.get("currency"),
            "base_currency": costing.get("base_currency"),
            "estimated_cost": costing.get("estimated_cost"),
            "actual_cost": costing.get("actual_cost"),
            "variance_amount": costing.get("variance_amount"),
            "lcv_id": costing.get("lcv_id"),
            "lcv_docstatus": costing.get("lcv_docstatus"),
            "stock_cost_effective": costing.get("stock_cost_effective"),
            "cost_items": [
                {
                    "name": r.get("name"),
                    "cost_type": r.get("cost_type"),
                    "status": r.get("status"),
                    "estimated_cost": r.get("estimated_cost"),
                    "actual_cost": r.get("actual_cost"),
                    "invoice_number": r.get("invoice_number"),
                }
                for r in (costing.get("cost_items") or [])
                if isinstance(r, dict)
            ],
            "items_to_allocate": [
                {
                    "item_code": r.get("item_code"),
                    "qty": r.get("qty"),
                    "base_amount": r.get("base_amount"),
                    "weight": r.get("weight"),
                    "volume": r.get("volume"),
                }
                for r in (costing.get("items_to_allocate") or [])
                if isinstance(r, dict)
            ],
        }
    elif task == "warehouse":
        wh = facts.get("warehouse") or {}
        core["warehouse"] = {
            "receipt_name": wh.get("receipt_name") or wh.get("name"),
            "receiving_status": wh.get("receiving_status"),
            "expected_qty": wh.get("expected_qty"),
            "received_qty": wh.get("received_qty"),
            "damaged_qty": wh.get("damaged_qty"),
            "missing_qty": wh.get("missing_qty"),
            "discrepancy_alert": bool(wh.get("discrepancy_alert")),
            "discrepancy_resolved": bool(wh.get("discrepancy_resolved")),
            "purchase_receipt": wh.get("purchase_receipt"),
            "stock_receipt_effective": bool(wh.get("stock_receipt_effective")),
            "po_status": wh.get("po_status"),
        }
        exc_items = (facts.get("exceptions") or {}).get("items") or []
        core["warehouse_exceptions"] = [
            {
                "id": e.get("id"),
                "status": e.get("status"),
                "action_progress": e.get("action_progress"),
            }
            for e in exc_items
            if isinstance(e, dict)
        ]
    elif task == "exception":
        exc_items = (facts.get("exceptions") or {}).get("items") or []
        core["exceptions"] = [
            {
                "id": e.get("id"),
                "status": e.get("status"),
                "action_progress": e.get("action_progress"),
                "resolution_blockers": e.get("resolution_blockers"),
                "responsibilities": e.get("responsibilities"),
            }
            for e in exc_items
            if isinstance(e, dict)
        ]
    return hashlib.sha256(json.dumps(core, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def _build_constraints(facts: Dict[str, Any]) -> Dict[str, Any]:
    exc_items = (facts.get("exceptions") or {}).get("items") or []
    return {
        "available_allocation_rules": list(facts.get("available_allocation_rules") or []),
        "allowed_departments": list(facts.get("allowed_departments") or []),
        "exception_ids": [str(e.get("id") or "") for e in exc_items if e.get("id")],
        "responsibilities": {
            str(e.get("id") or ""): [
                str(r.get("action_title") or "")
                for r in (e.get("responsibilities") or [])
                if r.get("action_title")
            ]
            for e in exc_items
            if e.get("id")
        },
    }


def context(case_id: str, task: str, document: Optional[str] = None):
    if task not in TASKS:
        frappe.throw("Nghiệp vụ AI không hợp lệ.")
    if not case_id or not frappe.db.exists("Trade Case", case_id):
        frappe.throw("Cần chọn hồ sơ ERP có thật trước khi phân tích.")
    case = frappe.get_doc("Trade Case", case_id)
    case.check_permission("read")
    if frappe.session.user == "Guest":
        frappe.throw("Cần đăng nhập để sử dụng AI nghiệp vụ.", frappe.PermissionError)
    facts, sources = collect_erp_context(case_id, include_digest=False)
    raw_depts = frappe.get_meta("Trade Action Item").get_field("department").options or ""
    facts["allowed_departments"] = [d.strip() for d in raw_depts.splitlines() if d.strip()]
    if task == "cost":
        from logistics_wizard.costing_engine.api import get_cost_dashboard_data

        data = get_cost_dashboard_data(case_id=case_id)
        facts["costing"] = {
            k: data.get(k)
            for k in (
                "cost_sheet_name",
                "currency",
                "base_currency",
                "estimated_cost",
                "actual_cost",
                "variance_amount",
                "variance_pct",
                "cost_items",
                "items_to_allocate",
                "allocation_error",
                "audit_checks",
                "summary",
                "lcv_id",
                "lcv_docstatus",
                "stock_cost_effective",
                "export_profitability",
            )
        }
        rows = data.get("items_to_allocate") or []
        facts["available_allocation_rules"] = [
            rule
            for rule, key in (
                ("By Value", "base_amount"),
                ("By Quantity", "qty"),
                ("By Weight", "weight"),
                ("By Volume", "volume"),
            )
            if case.trade_type == "Import" and rows and all(float(r.get(key) or 0) > 0 for r in rows)
        ]
        if document and document != data.get("cost_sheet_name"):
            frappe.throw("Cost Sheet không khớp hồ sơ đang phân tích. Hãy làm mới.")
    if task == "warehouse":
        from logistics_wizard.warehouse_engine.api import (
            get_case_warehouse_status,
            get_warehouse_receipt_status,
        )

        data = (
            get_warehouse_receipt_status(receipt_name=document)
            if document
            else get_case_warehouse_status(case_id=case_id)
        )
        if data.get("case_id") != case_id:
            frappe.throw("Phiếu kho không thuộc hồ sơ đang phân tích.")
        facts["warehouse"] = data
    if task in ("warehouse", "exception"):
        from logistics_wizard.exception_engine.operations import get_case_exceptions_summary

        incidents = get_case_exceptions_summary(case_id)
        for item in incidents["items"]:
            doc = frappe.get_doc("Shipment Exception", item["id"])
            doc.check_permission("read")
            item.update(
                description=doc.description,
                reference_doctype=doc.reference_doctype,
                reference_name=doc.reference_name,
            )
        if task == "exception" and document:
            incidents["items"] = [e for e in incidents["items"] if e["id"] == document]
            if not incidents["items"]:
                frappe.throw("Sự cố không còn hoạt động hoặc không thuộc hồ sơ này.")
        facts["exceptions"] = incidents
    return facts, sources


def navigation(facts: Dict[str, Any], task: str) -> List[Dict[str, Any]]:
    ids = {
        "cost": {"cost-sheet", "cost-dashboard", "purchase-receipt", "landed-cost-voucher"},
        "warehouse": {"warehouse-plan", "warehouse-count", "purchase-receipt", "warehouse-finish", "exceptions"},
        "exception": {"exceptions", "actions", "warehouse-plan", "purchase-receipt", "cost-dashboard"},
    }[task]
    result: List[Dict[str, Any]] = []
    for step in facts.get("next_steps") or []:
        if step["id"] not in ids:
            continue
        if step.get("name"):
            doc = frappe.get_doc(step["doctype"], step["name"])
            if not frappe.has_permission(doc.doctype, "read", doc):
                continue
        elif step["kind"] == "new" and not frappe.has_permission(step["doctype"], "create"):
            continue
        result.append({**step, "id": "nav:" + step["id"]})
    return result


def finish(
    agent_response: Dict[str, Any],
    facts: Dict[str, Any],
    task: str,
    document: Optional[str] = None,
) -> Dict[str, Any]:
    """Filter service proposals strictly against DB evidence and RBAC; never execute raw model actions."""
    actions = navigation(facts, task)
    raw_html = str((agent_response or {}).get("analysis_html") or "").strip()
    safe_html = sanitize_agent_html(raw_html)
    ok = bool((agent_response or {}).get("ok") and safe_html)
    answer = (
        safe_html
        if ok
        else "<p>AI chưa trả được phân tích hợp lệ. Các liên kết bên dưới được xác minh từ ERP; không phải đề xuất AI.</p>"
    )

    if ok and facts.get("status") not in TERMINAL_STATUSES:
        seen = set()
        raw_options = agent_response.get("allocation_options")
        for option in (raw_options if isinstance(raw_options, list) else [])[:4]:
            if not isinstance(option, dict):
                continue
            rule = option.get("rule")
            if task != "cost" or rule not in facts.get("available_allocation_rules", []) or rule in seen:
                continue
            seen.add(rule)
            actions.append(
                dict(
                    id="preview:" + rule,
                    kind="preview",
                    label="Xem trước: " + RULES[rule],
                    rule=rule,
                    reason=str(option.get("reason") or "")[:1000],
                    case_id=facts["case_id"],
                    cost_sheet=facts["costing"]["cost_sheet_name"],
                )
            )

        draft = agent_response.get("handling_draft")
        if task == "warehouse" and isinstance(draft, str) and draft.strip():
            receipt = facts["warehouse"].get("receipt_name") or facts["warehouse"].get("name")
            if receipt:
                doc = frappe.get_doc("Trade Warehouse Receipt", receipt)
                if frappe.has_permission(doc.doctype, "write", doc):
                    actions.append(
                        dict(
                            id="handling-draft",
                            kind="handling",
                            label="Dùng nội dung đề xuất trên phiếu kho",
                            case_id=facts["case_id"],
                            name=receipt,
                            notes=draft.strip()[:6000],
                        )
                    )

        incidents = {e["id"]: e for e in (facts.get("exceptions") or {}).get("items", [])}
        if task in ("warehouse", "exception") and frappe.has_permission("Trade Action Item", "create"):
            raw_work = agent_response.get("work_items")
            for item in (raw_work if isinstance(raw_work, list) else [])[:8]:
                if not isinstance(item, dict):
                    continue
                incident = incidents.get(str(item.get("exception_id") or ""))
                title = str(item.get("action_title") or "").strip()[:140]
                dept = item.get("department")
                if not incident or not incident.get("can_write") or not title or dept not in facts["allowed_departments"]:
                    continue
                if incident.get("responsibilities") and title not in [r["action_title"] for r in incident["responsibilities"]]:
                    continue
                key = (incident["id"], title)
                if key in seen:
                    continue
                seen.add(key)
                actions.append(
                    dict(
                        id="work:" + str(len(actions)),
                        kind="assignment",
                        label="Soạn việc: " + title,
                        case_id=facts["case_id"],
                        exception_id=incident["id"],
                        action_title=title,
                        department=dept,
                        notes=str(item.get("notes") or "")[:6000],
                        priority=item.get("priority") if item.get("priority") in VALID_PRIORITIES else "Medium",
                    )
                )

    analysis_id = str(uuid.uuid4())
    frappe.cache.set_value(
        "business_ai:" + analysis_id,
        dict(
            user=frappe.session.user,
            case_id=facts["case_id"],
            task=task,
            document=document,
            signature=scoped_signature(facts, task, document),
            actions=actions,
        ),
        expires_in_sec=CACHE_TTL_SECONDS,
    )
    return dict(
        answer=answer,
        ai_available=ok,
        analysis_id=analysis_id,
        actions=actions,
        meta=agent_response.get("meta") if isinstance(agent_response, dict) else {},
        error="" if ok else "AI không khả dụng hoặc phản hồi sai định dạng. Vui lòng thử lại sau.",
    )


@frappe.whitelist()
def analyze(case_id: str, task: str, document: Optional[str] = None) -> Dict[str, Any]:
    """Stateless Business AI endpoint for M4–M6; never touches AI Copilot Session."""
    facts, _ = context(case_id, task, document)
    agent_resp = analyze_business_task(
        task=task,
        case_status=str(facts.get("status") or "Active"),
        erp_facts=facts,
        constraints=_build_constraints(facts),
        document=document,
    )
    result = finish(agent_resp, facts, task, document)
    return {
        "success": True,
        "case_id": facts["case_id"],
        "task": task,
        "answer": result["answer"],
        "business_analysis": result,
    }


@frappe.whitelist()
def prepare_navigation(case_id: str, task: str, step_id: str) -> Dict[str, Any]:
    facts, _ = context(case_id, task)
    action = next((a for a in navigation(facts, task) if a["id"] == "nav:" + step_id), None)
    if not action or action.get("blocked"):
        frappe.throw((action or {}).get("reason") or "Chưa đủ điều kiện mở bước xử lý.")
    return action


@frappe.whitelist()
def prepare_action(analysis_id: str, action_id: str) -> Dict[str, Any]:
    stored = frappe.cache.get_value("business_ai:" + str(analysis_id))
    if not stored or stored["user"] != frappe.session.user:
        frappe.throw("Đề xuất hết hạn. Hãy phân tích lại.", frappe.PermissionError)
    facts, _ = context(stored["case_id"], stored["task"], stored.get("document"))
    action = next((a for a in stored["actions"] if a["id"] == action_id), None)
    if not action:
        frappe.throw("Hành động chưa được xác minh.")
    if not action_id.startswith("nav:") and scoped_signature(facts, stored["task"], stored.get("document")) != stored.get("signature"):
        frappe.throw("Dữ liệu ERP đã thay đổi. Hãy phân tích lại trước khi dùng đề xuất.")
    if not action_id.startswith("nav:") and facts.get("status") in TERMINAL_STATUSES:
        frappe.throw("Hồ sơ đã đóng/hủy; chỉ hỗ trợ phân tích và tra cứu.")
    if action_id.startswith("nav:"):
        action = next((a for a in navigation(facts, stored["task"]) if a["id"] == action_id), None)
        if not action or action.get("blocked"):
            frappe.throw((action or {}).get("reason") or "Chứng từ hoặc điều kiện nghiệp vụ đã thay đổi.")
    elif action["kind"] == "preview":
        from logistics_wizard.costing_engine.api import preview_allocation

        if action["rule"] not in facts.get("available_allocation_rules", []):
            frappe.throw("Dữ liệu nguồn đã đổi; cần phân tích lại phương án.")
        action = {**action, "preview": preview_allocation(action["cost_sheet"], rule=action["rule"])}
    elif action["kind"] == "handling":
        doc = frappe.get_doc("Trade Warehouse Receipt", action["name"])
        doc.check_permission("write")
        if doc.trade_case != stored["case_id"]:
            frappe.throw("Phiếu kho không thuộc hồ sơ.")
    elif action["kind"] == "assignment":
        incident = frappe.get_doc("Shipment Exception", action["exception_id"])
        incident.check_permission("write")
        if incident.trade_case != stored["case_id"] or incident.status in ("Resolved", "Closed"):
            frappe.throw("Sự cố đã thay đổi. Hãy phân tích lại.")
        if not frappe.has_permission("Trade Action Item", "create"):
            frappe.throw("Không đủ quyền tạo công việc.", frappe.PermissionError)
        existing = frappe.get_list(
            "Trade Action Item",
            filters=dict(
                trade_case=stored["case_id"],
                shipment_exception=incident.name,
                action_title=action["action_title"],
                status=["!=", "Cancelled"],
            ),
            pluck="name",
        )
        if existing:
            action = dict(kind="form", doctype="Trade Action Item", name=existing[0], case_id=stored["case_id"])
    return action
