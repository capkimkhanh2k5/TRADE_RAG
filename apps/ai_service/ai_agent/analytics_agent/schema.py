"""Whitelisted query-plan schema and zero-trust sanitizer for safe multi-case NLQ."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

ALLOWED_SCHEMAS: Dict[str, List[str]] = {
    "Trade Case": [
        "name",
        "case_title",
        "trade_type",
        "status",
        "current_stage",
        "overall_health",
        "priority",
        "supplier",
        "customer",
        "company",
        "currency",
        "order_amount",
        "shipping_mode",
        "incoterm",
        "origin_country",
        "origin_port",
        "destination_country",
        "destination_port",
        "case_owner",
        "department",
        "start_date",
        "target_completion_date",
        "actual_completion_date",
        "opened_date",
        "expected_close_date",
        "closed_date",
        "document_readiness_pct",
        "customs_lane",
        "customs_cleared",
    ],
    "Shipment Tracking": [
        "name",
        "flow_type",
        "trade_case",
        "carrier",
        "shipping_method",
        "status",
        "delay_days",
        "is_delayed",
        "is_stale",
        "etd",
        "atd",
        "eta",
        "ata",
        "free_days_dem",
        "free_days_det",
        "origin_port",
        "destination_port",
    ],
    "Trade Document": [
        "name",
        "trade_case",
        "trade_type",
        "document_code",
        "document_name",
        "category",
        "is_mandatory",
        "required_before_stage",
        "status",
        "expiry_date",
        "deadline",
        "ocr_status",
        "cross_check_status",
    ],
    "Customs Declaration": [
        "name",
        "trade_case",
        "trade_type",
        "declaration_no",
        "workflow_status",
        "customs_lane",
        "clearance_status",
        "co_form",
        "license_status",
        "inspection_status",
        "primary_hs_code",
        "total_customs_value",
        "total_duty_tax",
    ],
    "Shipment Exception": [
        "name",
        "trade_case",
        "shipment_tracking",
        "carrier",
        "rule_code",
        "source_module",
        "exception_type",
        "severity",
        "status",
        "raised_at",
        "title",
        "assigned_to",
        "department",
        "due_date",
        "delay_days",
    ],
    "Trade Cost Sheet": [
        "name",
        "trade_case",
        "case_title",
        "trade_type",
        "status",
        "company",
        "posting_date",
        "currency",
        "allocation_rule",
        "total_purchase_value",
        "total_estimated_cost",
        "total_actual_cost",
        "variance_amount",
        "variance_pct",
        "actual_landed_cost",
        "cost_finalization_status",
        "export_revenue",
        "export_gross_margin",
        "export_net_profit",
    ],
}

ALLOWED_OPERATORS = {"=", "!=", ">", ">=", "<", "<=", "like", "in", "between"}
ALLOWED_AGGREGATES = {"count", "sum", "avg", "min", "max"}

_UNSAFE_IDENT_RE = re.compile(r"[;\n\r`\"'()]|\b(select|union|drop|delete|update|insert|exec|--|/\*)\b", re.IGNORECASE)


class NlqFilter(BaseModel):
    field: str
    op: Literal["=", "!=", ">", ">=", "<", "<=", "like", "in", "between"] = "="
    value: Any


class NlqAggregate(BaseModel):
    op: Literal["count", "sum", "avg", "min", "max"]
    field: str = "name"
    alias: str = ""


class NlqQueryPlan(BaseModel):
    supported: bool = True
    unsupported_reason: str = ""
    doctype: str = "Trade Case"
    fields: List[str] = Field(default_factory=list)
    filters: List[NlqFilter] = Field(default_factory=list)
    group_by: Optional[str] = None
    aggregates: List[NlqAggregate] = Field(default_factory=list)
    order_by: Optional[str] = None
    order_dir: Literal["asc", "desc"] = "desc"
    limit: int = 20
    intent_summary: str = ""


def _is_safe_field(doctype: str, field_name: Any) -> bool:
    if not isinstance(field_name, str):
        return False
    cleaned = field_name.strip()
    if not cleaned or _UNSAFE_IDENT_RE.search(cleaned):
        return False
    return cleaned in ALLOWED_SCHEMAS.get(doctype, ())


def validate_and_sanitize_plan(raw_plan: Dict[str, Any]) -> Dict[str, Any]:
    """Strictly validate and normalize an LLM-produced NLQ plan against the whitelist."""
    if not isinstance(raw_plan, dict):
        return {"supported": False, "unsupported_reason": "Kế hoạch truy vấn không hợp lệ."}

    if raw_plan.get("supported") is False:
        reason = str(raw_plan.get("unsupported_reason") or "Yêu cầu không nằm trong phạm vi truy vấn chỉ đọc được hỗ trợ.").strip()
        return {
            "supported": False,
            "unsupported_reason": reason[:500],
            "doctype": "",
            "fields": [],
            "filters": [],
            "group_by": None,
            "aggregates": [],
            "order_by": None,
            "order_dir": "desc",
            "limit": 20,
            "intent_summary": str(raw_plan.get("intent_summary") or "")[:300],
        }

    doctype = str(raw_plan.get("doctype") or "").strip()
    if doctype not in ALLOWED_SCHEMAS:
        return {
            "supported": False,
            "unsupported_reason": f"Đối tượng dữ liệu '{doctype or '(trống)'}' không nằm trong danh sách được phép truy vấn.",
            "doctype": "",
            "fields": [],
            "filters": [],
            "group_by": None,
            "aggregates": [],
            "order_by": None,
            "order_dir": "desc",
            "limit": 20,
            "intent_summary": "",
        }

    allowed_fields = ALLOWED_SCHEMAS[doctype]

    clean_fields: List[str] = []
    for f in raw_plan.get("fields") or []:
        if _is_safe_field(doctype, f):
            fname = f.strip()
            if fname not in clean_fields:
                clean_fields.append(fname)
        else:
            return {
                "supported": False,
                "unsupported_reason": f"Trường '{f}' không được phép truy vấn trên '{doctype}'.",
                "doctype": "",
                "fields": [],
                "filters": [],
                "group_by": None,
                "aggregates": [],
                "order_by": None,
                "order_dir": "desc",
                "limit": 20,
                "intent_summary": "",
            }
    if not clean_fields:
        clean_fields = list(allowed_fields[:6])

    clean_filters: List[Dict[str, Any]] = []
    for flt in raw_plan.get("filters") or []:
        if not isinstance(flt, dict):
            continue
        field = str(flt.get("field") or "").strip()
        op = str(flt.get("op") or "=").strip().lower()
        val = flt.get("value")
        if not _is_safe_field(doctype, field):
            return {
                "supported": False,
                "unsupported_reason": f"Trường lọc '{field}' không hợp lệ trên '{doctype}'.",
                "doctype": "",
                "fields": [],
                "filters": [],
                "group_by": None,
                "aggregates": [],
                "order_by": None,
                "order_dir": "desc",
                "limit": 20,
                "intent_summary": "",
            }
        if op not in ALLOWED_OPERATORS:
            return {
                "supported": False,
                "unsupported_reason": f"Toán tử '{op}' không được hỗ trợ.",
                "doctype": "",
                "fields": [],
                "filters": [],
                "group_by": None,
                "aggregates": [],
                "order_by": None,
                "order_dir": "desc",
                "limit": 20,
                "intent_summary": "",
            }
        if op == "in" and not isinstance(val, list):
            val = [v.strip() for v in str(val or "").split(",") if v.strip()]
        elif op == "between" and (not isinstance(val, list) or len(val) != 2):
            return {
                "supported": False,
                "unsupported_reason": "Bộ lọc khoảng thời gian/giá trị ('between') cần đúng 2 mốc.",
                "doctype": "",
                "fields": [],
                "filters": [],
                "group_by": None,
                "aggregates": [],
                "order_by": None,
                "order_dir": "desc",
                "limit": 20,
                "intent_summary": "",
            }
        clean_filters.append({"field": field, "op": op, "value": val})

    group_by = raw_plan.get("group_by")
    if group_by is not None:
        if isinstance(group_by, list):
            gb_parts = [str(p).strip() for p in group_by if str(p).strip()]
        else:
            raw_gb = str(group_by).strip()
            if raw_gb and _UNSAFE_IDENT_RE.search(raw_gb):
                gb_parts = [raw_gb]
            else:
                gb_parts = [p.strip() for p in raw_gb.split(",") if p.strip()] if raw_gb else []
        if not gb_parts:
            group_by = None
        else:
            for part in gb_parts:
                if not _is_safe_field(doctype, part):
                    return {
                        "supported": False,
                        "unsupported_reason": f"Trường nhóm '{part}' không hợp lệ trên '{doctype}'.",
                        "doctype": "",
                        "fields": [],
                        "filters": [],
                        "group_by": None,
                        "aggregates": [],
                        "order_by": None,
                        "order_dir": "desc",
                        "limit": 20,
                        "intent_summary": "",
                    }
                if part not in clean_fields:
                    clean_fields.append(part)
            group_by = "currency" if "currency" in gb_parts else gb_parts[0]

    clean_aggs: List[Dict[str, str]] = []
    for agg in raw_plan.get("aggregates") or []:
        if not isinstance(agg, dict):
            continue
        op = str(agg.get("op") or "").strip().lower()
        field = str(agg.get("field") or "name").strip()
        alias = str(agg.get("alias") or f"{op}_{field}").strip()
        if op not in ALLOWED_AGGREGATES:
            continue
        if not _is_safe_field(doctype, field):
            return {
                "supported": False,
                "unsupported_reason": f"Trường tổng hợp '{field}' không hợp lệ trên '{doctype}'.",
                "doctype": "",
                "fields": [],
                "filters": [],
                "group_by": None,
                "aggregates": [],
                "order_by": None,
                "order_dir": "desc",
                "limit": 20,
                "intent_summary": "",
            }
        if field not in clean_fields:
            clean_fields.append(field)
        safe_alias = re.sub(r"[^a-zA-Z0-9_]", "_", alias)[:48] or f"{op}_{field}"
        clean_aggs.append({"op": op, "field": field, "alias": safe_alias})

    agg_aliases = {a["alias"] for a in clean_aggs}
    if group_by:
        agg_aliases.add("count")

    order_by = raw_plan.get("order_by")
    if order_by is not None:
        ob = str(order_by).strip()
        if not ob:
            order_by = None
        elif ob in agg_aliases:
            order_by = None
        elif not _is_safe_field(doctype, ob):
            return {
                "supported": False,
                "unsupported_reason": f"Trường sắp xếp '{ob}' không hợp lệ trên '{doctype}'.",
                "doctype": "",
                "fields": [],
                "filters": [],
                "group_by": None,
                "aggregates": [],
                "order_by": None,
                "order_dir": "desc",
                "limit": 20,
                "intent_summary": "",
            }
        else:
            order_by = ob

    order_dir = str(raw_plan.get("order_dir") or "desc").strip().lower()
    if order_dir not in ("asc", "desc"):
        order_dir = "desc"

    try:
        limit = int(raw_plan.get("limit") or 20)
    except (TypeError, ValueError):
        limit = 20
    limit = max(1, min(50, limit))

    return {
        "supported": True,
        "unsupported_reason": "",
        "doctype": doctype,
        "fields": clean_fields,
        "filters": clean_filters,
        "group_by": group_by,
        "aggregates": clean_aggs,
        "order_by": order_by,
        "order_dir": order_dir,
        "limit": limit,
        "intent_summary": str(raw_plan.get("intent_summary") or "")[:300].strip(),
    }
