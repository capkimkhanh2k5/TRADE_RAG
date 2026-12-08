"""Zero-trust read-only Frappe ORM executor for multi-case NLQ (NO raw SQL)."""

from __future__ import annotations

import logging
import re
from datetime import date
from typing import Any, Callable, Dict, List, Optional

try:
    import frappe
    from frappe import _
except ImportError:
    frappe = None
    _ = lambda s: s

from .agent_client import plan_nlq_query, sanitize_agent_html, summarize_nlq_results

logger = logging.getLogger("logistics_wizard.copilot.analytics_executor")


def _frappe_whitelist():
    if frappe and hasattr(frappe, "whitelist"):
        return frappe.whitelist()
    return lambda fn: fn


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

_MULTI_CASE_PATTERNS = (
    r"\btổng\s+(?:số|chi\s*phí|giá\s*trị|lô|hồ\s*sơ|thuế)\b",
    r"\bbao\s+nhiêu\s+(?:lô|hồ\s*sơ|vận\s*đơn|tờ\s*khai|sự\s*cố|chứng\s*từ)\b",
    r"\b(?:liệt\s*kê|danh\s*sách|thống\s*kê|báo\s*cáo|tổng\s*hợp)\b",
    r"\b(?:các\s+lô|những\s+lô|các\s+hồ\s*sơ|những\s+hồ\s*sơ|tất\s+cả\s+(?:các\s+)?(?:lô|hồ\s*sơ|vận\s*đơn|sự\s*cố))\b",
    r"\b(?:trễ|chậm)\s*(?:hơn|>|>=|trên|từ)\s*\d+\s*ngày\b",
    r"\bquá\s*hạn\b",
    r"\b(?:trong\s+tháng|tháng\s+này|tuần\s+này|quý\s+này|năm\s+nay)\b",
    r"\btop\s+\d+\b",
    r"\btheo\s+(?:hãng\s+tàu|nước|cảng|luồng|trạng\s+thái|phòng\s+ban)\b",
)


def is_multi_case_analytics_query(query: str, resolved_case_id: Optional[str]) -> bool:
    """Detect whether the user is asking a cross-case/management analytics question."""
    if resolved_case_id:
        return False
    text = (query or "").strip().lower()
    if not text:
        return False
    return any(re.search(pat, text, re.IGNORECASE) for pat in _MULTI_CASE_PATTERNS)


def validate_query_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
    """Server-side zero-trust validation of an NLQ plan before touching Frappe ORM."""
    if not isinstance(plan, dict) or not plan.get("supported"):
        reason = (plan or {}).get("unsupported_reason") or "Yêu cầu truy vấn không được hỗ trợ."
        raise ValueError(str(reason))

    doctype = str(plan.get("doctype") or "").strip()
    if doctype not in ALLOWED_SCHEMAS:
        raise ValueError(f"DocType '{doctype}' không nằm trong danh sách được phép truy vấn.")

    allowed_fields = set(ALLOWED_SCHEMAS[doctype])

    def _check_field(fname: Any, label: str) -> str:
        if not isinstance(fname, str):
            raise ValueError(f"{label} không hợp lệ.")
        cleaned = fname.strip()
        if not cleaned or _UNSAFE_IDENT_RE.search(cleaned) or cleaned not in allowed_fields:
            raise ValueError(f"{label} '{cleaned}' không được phép trên {doctype}.")
        return cleaned

    fields = [_check_field(f, "Trường dữ liệu") for f in (plan.get("fields") or [])]
    if not fields:
        fields = ALLOWED_SCHEMAS[doctype][:6]

    orm_filters: List[List[Any]] = []
    for flt in plan.get("filters") or []:
        if not isinstance(flt, dict):
            raise ValueError("Bộ lọc không hợp lệ.")
        f_name = _check_field(flt.get("field"), "Trường lọc")
        op = str(flt.get("op") or "=").strip().lower()
        if op not in ALLOWED_OPERATORS:
            raise ValueError(f"Toán tử '{op}' không được hỗ trợ.")
        val = flt.get("value")
        if op == "like" and isinstance(val, str) and "%" not in val:
            val = f"%{val.strip()}%"
        elif op == "in" and not isinstance(val, list):
            val = [v.strip() for v in str(val or "").split(",") if v.strip()]
        elif op == "between" and (not isinstance(val, list) or len(val) != 2):
            raise ValueError("Toán tử 'between' yêu cầu đúng 2 giá trị.")
        orm_filters.append([doctype, f_name, op, val])

    group_by = plan.get("group_by")
    if group_by is not None:
        group_by = _check_field(group_by, "Trường nhóm")
        if group_by not in fields:
            fields.append(group_by)

    clean_aggs: List[Dict[str, str]] = []
    for agg in plan.get("aggregates") or []:
        if not isinstance(agg, dict):
            raise ValueError("Phép tổng hợp không hợp lệ.")
        op = str(agg.get("op") or "").strip().lower()
        if op not in ALLOWED_AGGREGATES:
            raise ValueError(f"Phép tổng hợp '{op}' không được hỗ trợ.")
        afield = _check_field(agg.get("field") or "name", "Trường tổng hợp")
        if afield not in fields:
            fields.append(afield)
        alias = re.sub(r"[^a-zA-Z0-9_]", "_", str(agg.get("alias") or f"{op}_{afield}"))[:48]
        clean_aggs.append({"op": op, "field": afield, "alias": alias or f"{op}_{afield}"})

    order_by_expr = None
    if plan.get("order_by"):
        ob_field = _check_field(plan.get("order_by"), "Trường sắp xếp")
        order_dir = "asc" if str(plan.get("order_dir") or "desc").lower() == "asc" else "desc"
        order_by_expr = f"`tab{doctype}`.`{ob_field}` {order_dir}"

    try:
        limit = int(plan.get("limit") or 20)
    except (TypeError, ValueError):
        limit = 20
    limit = max(1, min(50, limit))

    return {
        "doctype": doctype,
        "fields": list(dict.fromkeys(fields)),
        "orm_filters": orm_filters,
        "group_by": group_by,
        "aggregates": clean_aggs,
        "order_by": order_by_expr,
        "limit": limit,
        "needs_aggregation": bool(group_by or clean_aggs),
    }


def _compute_agg_value(rows: List[Dict[str, Any]], op: str, field: str) -> Any:
    if op == "count":
        return len(rows)
    nums: List[float] = []
    for r in rows:
        raw = r.get(field)
        if raw is None or raw == "":
            continue
        try:
            nums.append(float(raw))
        except (TypeError, ValueError):
            continue
    if not nums:
        return 0
    if op == "sum":
        return round(sum(nums), 2)
    if op == "avg":
        return round(sum(nums) / len(nums), 2)
    if op == "min":
        return round(min(nums), 2)
    if op == "max":
        return round(max(nums), 2)
    return 0


def execute_safe_orm_plan(
    plan: Dict[str, Any],
    *,
    list_fn: Optional[Callable[..., List[Dict[str, Any]]]] = None,
    permission_fn: Optional[Callable[[str, str], bool]] = None,
) -> Dict[str, Any]:
    """Execute a validated query plan strictly through Frappe RBAC + ORM get_list (never raw SQL)."""
    validated = validate_query_plan(plan)
    doctype = validated["doctype"]

    has_perm = permission_fn
    if has_perm is None and frappe and hasattr(frappe, "has_permission"):
        has_perm = lambda dt, ptype: bool(frappe.has_permission(dt, ptype))
    if has_perm is not None and not has_perm(doctype, "read"):
        if frappe and hasattr(frappe, "PermissionError"):
            frappe.throw(_("Bạn không có quyền xem dữ liệu {0}.").format(doctype), frappe.PermissionError)
        raise PermissionError(f"Permission denied reading {doctype}")

    query_fn = list_fn
    if query_fn is None:
        if not frappe or not hasattr(frappe, "get_list"):
            raise RuntimeError("Frappe ORM không khả dụng ngoài môi trường server.")
        query_fn = frappe.get_list

    fetch_limit = 200 if validated["needs_aggregation"] else validated["limit"]
    kwargs: Dict[str, Any] = {
        "filters": validated["orm_filters"],
        "fields": validated["fields"],
        "limit_page_length": fetch_limit,
    }
    if validated["order_by"]:
        kwargs["order_by"] = validated["order_by"]

    raw_rows = list(query_fn(doctype, **kwargs) or [])
    rows = [dict(r) for r in raw_rows[: validated["limit"]]]

    aggregates_summary: Dict[str, Any] = {}
    for agg in validated["aggregates"]:
        aggregates_summary[agg["alias"]] = _compute_agg_value(raw_rows, agg["op"], agg["field"])

    groups: List[Dict[str, Any]] = []
    group_by = validated["group_by"]
    if group_by:
        buckets: Dict[str, List[Dict[str, Any]]] = {}
        for r in raw_rows:
            key = str(r.get(group_by) or "(Trống)")
            buckets.setdefault(key, []).append(r)
        for key, bucket_rows in list(buckets.items())[: validated["limit"]]:
            entry: Dict[str, Any] = {group_by: key, "count": len(bucket_rows)}
            for agg in validated["aggregates"]:
                entry[agg["alias"]] = _compute_agg_value(bucket_rows, agg["op"], agg["field"])
            groups.append(entry)

    return {
        "doctype": doctype,
        "rows": rows,
        "summary_stats": {
            "total_matched": len(raw_rows),
            "truncated_for_agg": len(raw_rows) >= 200 and validated["needs_aggregation"],
            "aggregates": aggregates_summary,
            "groups": groups,
        },
    }


@_frappe_whitelist()
def run_nlq_query(
    question: str,
    *,
    plan_fn: Optional[Callable[[str, str], Dict[str, Any]]] = None,
    summarize_fn: Optional[Callable[..., Dict[str, Any]]] = None,
    list_fn: Optional[Callable[..., List[Dict[str, Any]]]] = None,
    permission_fn: Optional[Callable[[str, str], bool]] = None,
) -> Dict[str, Any]:
    """End-to-end safe multi-case NLQ: LLM query plan -> RBAC ORM execution -> Vietnamese summary."""
    q = (question or "").strip()
    if not q:
        return {"ok": False, "error": "Câu hỏi trống."}

    planner = plan_fn or plan_nlq_query
    plan_res = planner(q, date.today().isoformat())
    if not isinstance(plan_res, dict) or not plan_res.get("ok"):
        return {
            "ok": False,
            "error": str((plan_res or {}).get("error") or "Không thể lập kế hoạch truy vấn đa hồ sơ."),
            "query_plan": (plan_res or {}).get("query_plan") or {},
            "meta": (plan_res or {}).get("meta") or {},
        }

    plan = plan_res.get("query_plan") or {}
    if not plan.get("supported"):
        return {
            "ok": False,
            "unsupported": True,
            "error": str(plan.get("unsupported_reason") or "Truy vấn nằm ngoài phạm vi chỉ đọc được hỗ trợ."),
            "query_plan": plan,
            "meta": plan_res.get("meta") or {},
        }

    try:
        exec_res = execute_safe_orm_plan(plan, list_fn=list_fn, permission_fn=permission_fn)
    except PermissionError:
        raise
    except Exception as exc:
        logger.warning("Safe ORM execution rejected plan: %s", exc)
        return {"ok": False, "error": str(exc), "query_plan": plan, "meta": plan_res.get("meta") or {}}

    summarizer = summarize_fn or summarize_nlq_results
    sum_res = summarizer(
        question=q,
        query_plan=plan,
        rows=exec_res["rows"],
        summary_stats=exec_res["summary_stats"],
    )
    answer_html = sanitize_agent_html(sum_res.get("summary_html") or "")
    return {
        "ok": True,
        "doctype": exec_res["doctype"],
        "query_plan": plan,
        "rows": exec_res["rows"],
        "summary_stats": exec_res["summary_stats"],
        "answer_markdown": sum_res.get("summary_markdown") or "",
        "answer_html": answer_html,
        "meta": sum_res.get("meta") or plan_res.get("meta") or {},
    }
