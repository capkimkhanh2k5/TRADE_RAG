"""M6 Exception AI Agent runner."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from ai_agent.warehouse_agent.agent import filter_work_items
from core.context_compactor import compact_erp_facts, wrap_erp_facts
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html

from .prompt import EXCEPTION_SYSTEM_PROMPT
from .schema import ExceptionAnalysisOutput

TERMINAL_STATUSES = {"Closed", "Completed", "Cancelled"}


def analyze_exception(
    erp_facts: Dict[str, Any],
    *,
    allowed_departments: Optional[List[str]] = None,
    exception_ids: Optional[List[str]] = None,
    responsibilities: Optional[Dict[str, List[str]]] = None,
    case_status: str = "Active",
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Run M6 exception root-cause & action assignment analysis."""
    compacted = compact_erp_facts(erp_facts, task="exception")
    messages = [
        {"role": "system", "content": EXCEPTION_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Nhiệm vụ: Giải thích nguyên nhân có bằng chứng, ảnh hưởng, phòng ban và trình tự xử lý sự cố; "
                "soạn nội dung giao việc để người dùng xác nhận.\n\n"
                f"{wrap_erp_facts(compacted)}"
            ),
        },
    ]

    schema = ExceptionAnalysisOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("business_exception", messages, json_schema=schema, json_mode=True)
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
            "error": str(resp.get("error") or "AI chưa trả được phân tích sự cố hợp lệ."),
        }

    md = parsed["analysis"][:14000].strip()
    work_items: List[Dict[str, str]] = []
    if case_status not in TERMINAL_STATUSES:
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
        "handling_draft": "",
        "work_items": work_items,
        "meta": meta,
        "error": "",
    }
