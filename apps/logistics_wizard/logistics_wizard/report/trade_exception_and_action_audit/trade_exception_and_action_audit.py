# Copyright (c) 2026, Logistics Wizard and contributors
# For license information, please see license.txt

"""Script Report: Trade Exception and Action Audit (Module 7)."""

from typing import Any, Dict, List, Optional, Tuple

try:
    import frappe
except ImportError:
    frappe = None


def execute(filters: Optional[Dict[str, Any]] = None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    filters = filters or {}
    columns = [
        {"fieldname": "name", "label": "Mã sự cố", "fieldtype": "Link", "options": "Shipment Exception", "width": 140},
        {"fieldname": "trade_case", "label": "Trade Case", "fieldtype": "Link", "options": "Trade Case", "width": 140},
        {"fieldname": "source_module", "label": "Phân hệ", "fieldtype": "Data", "width": 100},
        {"fieldname": "rule_code", "label": "Mã quy tắc", "fieldtype": "Data", "width": 160},
        {"fieldname": "exception_type", "label": "Loại sự cố", "fieldtype": "Data", "width": 150},
        {"fieldname": "severity", "label": "Mức độ", "fieldtype": "Data", "width": 90},
        {"fieldname": "status", "label": "Trạng thái", "fieldtype": "Data", "width": 110},
        {"fieldname": "department", "label": "Phòng ban", "fieldtype": "Data", "width": 110},
        {"fieldname": "assigned_to", "label": "Người xử lý", "fieldtype": "Data", "width": 140},
        {"fieldname": "escalation_level", "label": "Escalation", "fieldtype": "Int", "width": 90},
        {"fieldname": "due_date", "label": "Hạn xử lý", "fieldtype": "Date", "width": 110},
        {"fieldname": "resolved_at", "label": "Thời điểm đóng", "fieldtype": "Datetime", "width": 150},
        {"fieldname": "is_active", "label": "Đang hoạt động", "fieldtype": "Check", "width": 100},
        {"fieldname": "actions_open", "label": "Việc đang mở", "fieldtype": "Int", "width": 100},
        {"fieldname": "health", "label": "Case health", "fieldtype": "Data", "width": 100},
    ]

    if not (frappe and getattr(frappe, "db", None) and frappe.db.exists("DocType", "Shipment Exception")):
        return columns, []

    q_filters: Dict[str, Any] = {}
    if filters.get("trade_case"):
        q_filters["trade_case"] = filters["trade_case"]
    if filters.get("severity"):
        q_filters["severity"] = filters["severity"]
    if filters.get("status"):
        q_filters["status"] = filters["status"]

    rows = frappe.get_list(
        "Shipment Exception",
        filters=q_filters,
        fields=[
            "name", "trade_case", "source_module", "rule_code", "exception_type",
            "severity", "status", "department", "assigned_to", "escalation_level",
            "due_date", "resolved_at",
        ],
        order_by="raised_at desc", limit_page_length=0,
    ) or []

    from logistics_wizard.exception_engine.operations import case, get_case_exceptions_summary, get_case_action_items, ACTIVE
    case_data={}
    result=[]
    for row in rows:
        row=dict(row)
        try:
            case(row['trade_case'])
            if row['trade_case'] not in case_data:
                case_data[row['trade_case']] = (get_case_exceptions_summary(row['trade_case']),get_case_action_items(row['trade_case']))
            summary,actions=case_data[row['trade_case']]
        except frappe.PermissionError:
            continue
        row.update(is_active=int(row['status'] in ACTIVE),health=summary['health']['status'],
                   actions_open=sum(a['shipment_exception']==row['name'] for a in actions))
        result.append(row)
    return columns,result
