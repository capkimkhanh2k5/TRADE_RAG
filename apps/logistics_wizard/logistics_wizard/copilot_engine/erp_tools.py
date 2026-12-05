"""Live MariaDB ERPNext data tools for ERP_DATA and HYBRID_ERP_RAG branches."""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional, Tuple

import frappe

logger = logging.getLogger("logistics_wizard.copilot.erp_tools")

_CASE_ID_RE = re.compile(r"\b((?:IMP|EXP|TC)-\d{4}-\d{3,5})\b", re.IGNORECASE)


def resolve_case_id_from_query(
    query: str,
    fallback_case_id: Optional[str] = None,
    *,
    allow_default_latest: bool = True,
) -> Optional[str]:
    """Detect explicit Trade Case ID in user query, otherwise fall back to active or (optionally) latest Trade Case."""
    match = _CASE_ID_RE.search(query or "")
    if match:
        candidate = match.group(1).upper()
        if frappe.db.exists("Trade Case", candidate):
            return candidate
    if fallback_case_id and frappe.db.exists("Trade Case", fallback_case_id):
        return fallback_case_id
    if not allow_default_latest:
        return None
    first_tc = frappe.db.get_value("Trade Case", {}, "name", order_by="creation desc")
    return first_tc


def _fetch_case_items(tc_doc) -> List[Dict[str, Any]]:
    """Collect real line items from linked Purchase Order, Sales Order, or Customs Declaration."""
    items: List[Dict[str, Any]] = []
    po = tc_doc.get("purchase_order")
    so = tc_doc.get("sales_order")

    if po and frappe.db.exists("Purchase Order", po):
        for r in frappe.get_all(
            "Purchase Order Item",
            filters={"parent": po},
            fields=["item_code", "item_name", "description", "qty", "uom", "rate", "amount"],
            limit=10,
        ):
            items.append(
                {
                    "source": f"PO {po}",
                    "item_code": r.item_code,
                    "item_name": r.item_name,
                    "description": (r.description or "")[:240],
                    "qty": float(r.qty or 0),
                    "uom": r.uom,
                    "amount": float(r.amount or 0),
                }
            )
    elif so and frappe.db.exists("Sales Order", so):
        for r in frappe.get_all(
            "Sales Order Item",
            filters={"parent": so},
            fields=["item_code", "item_name", "description", "qty", "uom", "rate", "amount"],
            limit=10,
        ):
            items.append(
                {
                    "source": f"SO {so}",
                    "item_code": r.item_code,
                    "item_name": r.item_name,
                    "description": (r.description or "")[:240],
                    "qty": float(r.qty or 0),
                    "uom": r.uom,
                    "amount": float(r.amount or 0),
                }
            )

    # Also inspect Customs Declaration Items for any already proposed/approved HS codes
    decl_names = frappe.get_all("Customs Declaration", filters={"trade_case": tc_doc.name}, pluck="name", limit=3)
    for dname in decl_names:
        for r in frappe.get_all(
            "Customs Declaration Item",
            filters={"parent": dname},
            fields=[
                "item_name", "description", "approved_hs_code", "suggested_hs_code",
                "hs_approval_status", "qty", "customs_value",
            ],
            limit=10,
        ):
            items.append(
                {
                    "source": f"Customs Declaration {dname}",
                    "item_name": r.item_name,
                    "description": (r.description or "")[:240],
                    "approved_hs_code": r.approved_hs_code,
                    "suggested_hs_code": r.suggested_hs_code,
                    "hs_approval_status": r.hs_approval_status,
                    "qty": float(r.qty or 0),
                    "customs_value": float(r.customs_value or 0),
                }
            )
    return items


def collect_erp_context(
    case_id: Optional[str],
    *,
    need_costing: bool = False,
    need_tracking: bool = False,
    need_docs_customs: bool = False,
    include_items: bool = False,
    include_digest: bool = True,
) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
    """Read live MariaDB ERPNext data selectively based on Tier-0 router flags."""
    if not case_id or not frappe.db.exists("Trade Case", case_id):
        return {"error": "Không tìm thấy hồ sơ Trade Case nào trong MariaDB."}, []

    from logistics_wizard.api import get_trade_case_overview_data
    from logistics_wizard.costing_engine.api import get_cost_dashboard_data

    tc_doc = frappe.get_doc("Trade Case", case_id)
    tc_doc.check_permission("read")
    overview = get_trade_case_overview_data(case_id=case_id, include_ai_digest=include_digest) or {}
    header = overview.get("header") or {}
    summary = overview.get("summary") or {}

    facts: Dict[str, Any] = {
        "case_id": case_id,
        "case_title": tc_doc.get("case_title") or header.get("title"),
        "trade_type": tc_doc.get("trade_type") or header.get("trade_type"),
        "party": tc_doc.get("supplier") or tc_doc.get("customer") or header.get("supplier") or header.get("customer"),
        "incoterms": tc_doc.get("incoterms") or header.get("incoterms"),
        "origin_port": tc_doc.get("origin_port") or header.get("origin"),
        "destination_port": tc_doc.get("destination_port") or header.get("destination"),
        "transport_mode": tc_doc.get("transport_mode") or header.get("mode"),
        "current_stage": tc_doc.get("current_stage") or header.get("current_stage"),
        "status": tc_doc.get("status") or header.get("status"),
        "purchase_order": tc_doc.get("purchase_order"),
        "sales_order": tc_doc.get("sales_order"),
        "order_amount": float(tc_doc.get("order_amount") or 0),
        "currency": tc_doc.get("currency") or "USD",
    }
    facts["next_steps"] = overview.get("next_steps", [])
    facts["warehouse"] = overview.get("warehouse_readiness", {})
    facts["exceptions"] = overview.get("open_exceptions", {})
    facts["actions"] = overview.get("action_items", overview.get("upcoming_actions", []))
    sources: List[Dict[str, str]] = [
        {
            "id": f"case-{case_id}",
            "title": f"Trade Case {case_id}",
            "snippet": (
                f"{facts['trade_type']} | Đối tác: {facts['party'] or 'N/A'} | "
                f"{facts['origin_port']} -> {facts['destination_port']} | Giai đoạn: {facts['current_stage']}"
            ),
        }
    ]

    # Always include items when requested (HYBRID_ERP_RAG or docs/customs)
    if include_items or need_docs_customs:
        facts["items"] = _fetch_case_items(tc_doc)

    # 1. Costing & Landed Cost
    if need_costing:
        try:
            cost_res = get_cost_dashboard_data(case_id=case_id) or {}
            cost_data = (cost_res.get("cases") or {}).get(case_id)
            if not cost_data and cost_res.get("success") and (cost_res.get("has_cost_sheet") or cost_res.get("cost_items")):
                cost_data = cost_res
            if cost_data:
                facts["costing"] = {
                    "estimated_cost": float(cost_data.get("estimated_cost") or 0),
                    "actual_cost": float(cost_data.get("actual_cost") or 0),
                    "variance_amount": float(cost_data.get("variance_amount") or 0),
                    "variance_pct": float(cost_data.get("variance_pct") or 0),
                    "status": cost_data.get("status"),
                    "lcv_id": cost_data.get("lcv_id") or "Chưa phát hành LCV",
                    "cost_items": (cost_data.get("cost_items") or [])[:8],
                    "export_profitability": cost_data.get("export_profitability"),
                }
                sources.append(
                    {
                        "id": f"cost-{case_id}",
                        "title": f"Trade Cost Sheet #{case_id}",
                        "snippet": (
                            f"Dự toán: {facts['costing']['estimated_cost']:,.2f} | "
                            f"Thực tế: {facts['costing']['actual_cost']:,.2f} | "
                            f"Chênh lệch: {facts['costing']['variance_amount']:+,.2f} ({facts['costing']['variance_pct']:+.1f}%)"
                        ),
                    }
                )
        except Exception as exc:
            logger.warning("Costing tool error for %s: %s", case_id, exc)

    # 2. Shipment Tracking & Exceptions
    if need_tracking:
        ship_row: Dict[str, Any] = {}
        try:
            ship_fields = [
                "name", "tracking_number", "carrier", "shipping_method", "status",
                "origin_port", "destination_port", "eta", "etd", "delay_days",
                "vessel_name", "flight_number", "container_id",
            ]
            srows = frappe.get_all(
                "Shipment Tracking",
                filters={"trade_case": case_id},
                fields=ship_fields,
                limit=1,
            )
            if not srows and tc_doc.get("shipment_tracking"):
                srows = frappe.get_all(
                    "Shipment Tracking",
                    filters={"name": tc_doc.get("shipment_tracking")},
                    fields=ship_fields,
                    limit=1,
                )
            if srows:
                ship_row = dict(srows[0])
                ship_row["eta"] = str(ship_row.get("eta") or "")
                ship_row["etd"] = str(ship_row.get("etd") or "")
        except Exception as exc:
            logger.warning("Tracking tool error for %s: %s", case_id, exc)

        excs = (overview.get("open_exceptions") or {}).get("items") or []
        facts["tracking"] = {
            "shipment": ship_row,
            "open_exceptions_count": len(excs),
            "exceptions": [
                {
                    "type": e.get("exception_type") or e.get("type"),
                    "severity": e.get("severity"),
                    "title": e.get("title") or e.get("description"),
                    "status": e.get("status"),
                }
                for e in excs[:5]
            ],
        }
        if ship_row:
            sources.append(
                {
                    "id": f"ship-{ship_row.get('name')}",
                    "title": f"Shipment Tracking {ship_row.get('name')}",
                    "snippet": (
                        f"Vận đơn: {ship_row.get('tracking_number')} | Hãng: {ship_row.get('carrier')} | "
                        f"Trạng thái: {ship_row.get('status')} | ETA: {ship_row.get('eta')} | Delay: {ship_row.get('delay_days', 0)} ngày"
                    ),
                }
            )

    # 3. Documents, Customs Declarations & Action Items
    if need_docs_customs:
        docs = frappe.get_all(
            "Trade Document",
            filters={"trade_case": case_id},
            fields=["name", "document_code", "document_name", "category", "status", "is_mandatory"],
            limit=15,
        )
        decls = frappe.get_all(
            "Customs Declaration",
            filters={"trade_case": case_id},
            fields=[
                "name", "declaration_no", "customs_lane", "workflow_status",
                "clearance_status", "primary_hs_code", "total_duty_tax",
            ],
            limit=5,
        )
        actions = frappe.get_all(
            "Trade Action Item",
            filters={"trade_case": case_id},
            fields=["name", "action_title", "department", "priority", "status", "due_date"],
            limit=10,
        )
        facts["docs_customs"] = {
            "documents_total": len(docs),
            "documents_verified": sum(1 for d in docs if d.status == "Verified"),
            "documents_missing_or_pending": [
                {"code": d.document_code, "name": d.document_name, "status": d.status, "mandatory": bool(d.is_mandatory)}
                for d in docs
                if d.status != "Verified"
            ][:8],
            "customs_declarations": [dict(d) for d in decls],
            "action_items": [{**dict(a), "due_date": str(a.get("due_date") or "")} for a in actions],
        }
        sources.append(
            {
                "id": f"docs-{case_id}",
                "title": f"Chứng từ & Hải quan ({case_id})",
                "snippet": (
                    f"Chứng từ: {facts['docs_customs']['documents_verified']}/{len(docs)} đã duyệt | "
                    f"Tờ khai: {len(decls)} | Đầu việc mở: {len(actions)}"
                ),
            }
        )

    facts["summary"] = summary
    return facts, sources
