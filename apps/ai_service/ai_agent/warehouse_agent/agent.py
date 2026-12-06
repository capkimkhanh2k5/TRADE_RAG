"""M5 Warehouse Receiving AI Agent runner."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import compact_erp_facts, wrap_erp_facts
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html

from .prompt import WAREHOUSE_SYSTEM_PROMPT
from .schema import WarehouseAnalysisOutput

TERMINAL_STATUSES = {"Closed", "Completed", "Cancelled"}
VALID_PRIORITIES = {"Low", "Medium", "High", "Urgent"}


def filter_work_items(
    raw_items: Any,
    *,
    allowed_departments: List[str],
    allowed_exception_ids: List[str],
    responsibilities_by_exc: Dict[str, List[str]],
) -> List[Dict[str, str]]:
    """Pre-filter proposed work items against verified task constraints."""
    if not isinstance(raw_items, list):
        return []
    dept_set = set(allowed_departments)
    exc_set = set(allowed_exception_ids)
    out: List[Dict[str, str]] = []
    seen = set()
    for item in raw_items[:8]:
        if not isinstance(item, dict):
            continue
        exc_id = str(item.get("exception_id") or "").strip()
        dept = str(item.get("department") or "").strip()
        title = str(item.get("action_title") or "").strip()[:140]
        if exc_id not in exc_set or dept not in dept_set or not title:
            continue
        req_titles = responsibilities_by_exc.get(exc_id) or []
        if req_titles and title not in req_titles:
            continue
        key = (exc_id, title)
        if key in seen:
            continue
        seen.add(key)
        prio = str(item.get("priority") or "Medium").strip()
        out.append(
            {
                "exception_id": exc_id,
                "department": dept,
                "action_title": title,
                "notes": str(item.get("notes") or "")[:6000].strip(),
                "priority": prio if prio in VALID_PRIORITIES else "Medium",
            }
        )
    return out


def analyze_warehouse(
    erp_facts: Dict[str, Any],
    *,
    allowed_departments: Optional[List[str]] = None,
    exception_ids: Optional[List[str]] = None,
    responsibilities: Optional[Dict[str, List[str]]] = None,
    case_status: str = "Active",
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Run M5 warehouse receiving & discrepancy analysis."""
    compacted = compact_erp_facts(erp_facts, task="warehouse")
    messages = [
        {"role": "system", "content": WAREHOUSE_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Nhiệm vụ: Phân tích kiểm đếm, đề xuất xử lý thiếu/hỏng và soạn nội dung xử lý chênh lệch; "
                "chỉ rõ phiếu kho, PR và công việc cần làm.\n\n"
                f"{wrap_erp_facts(compacted)}"
            ),
        },
    ]

    schema = WarehouseAnalysisOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("business_warehouse", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str(resp.get("model") or ""),
        "provider": str(resp.get("provider") or ""),
        "elapsed_ms": float(resp.get("elapsed_ms") or 0.0),
        "fallback_used": bool(resp.get("fallback_used")),
    }

    parsed = parse_json_object(resp.get("content", "")) if resp.get("success") else None
    if not parsed or not isinstance(parsed.get("analysis"), str) or not parsed["analysis"].strip():
        return {
            "ok": False,
            "analysis_markdown": "",
            "analysis_html": "",
            "allocation_options": [],
            "handling_draft": "",
            "work_items": [],
            "meta": meta,
            "error": str(resp.get("error") or "AI chưa trả được phân tích kho hợp lệ."),
        }

    md = parsed["analysis"][:14000].strip()
    handling_draft = ""
    work_items: List[Dict[str, str]] = []
    if case_status not in TERMINAL_STATUSES:
        raw_draft = parsed.get("handling_draft")
        if isinstance(raw_draft, str) and raw_draft.strip():
            handling_draft = raw_draft.strip()[:6000]
        depts = allowed_departments if allowed_departments is not None else list(erp_facts.get("allowed_departments") or [])
        exc_items = (erp_facts.get("exceptions") or {}).get("items") or []
        exc_ids = exception_ids if exception_ids is not None else [str(e.get("id") or "") for e in exc_items]
        resp_map = responsibilities if responsibilities is not None else {
            str(e.get("id") or ""): [r.get("action_title") for r in (e.get("responsibilities") or []) if r.get("action_title")]
            for e in exc_items
        }
        work_items = filter_work_items(
            parsed.get("work_items"),
            allowed_departments=depts,
            allowed_exception_ids=exc_ids,
            responsibilities_by_exc=resp_map,
        )

    return {
        "ok": True,
        "analysis_markdown": md,
        "analysis_html": markdown_to_safe_html(md),
        "allocation_options": [],
        "handling_draft": handling_draft,
        "work_items": work_items,
        "meta": meta,
        "error": "",
    }
