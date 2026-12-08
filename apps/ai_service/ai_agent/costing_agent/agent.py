"""M4 Costing AI Agent runner."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import compact_erp_facts, wrap_erp_facts
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html

from .prompt import COST_SYSTEM_PROMPT
from .schema import CostAnalysisOutput

TERMINAL_STATUSES = {"Closed", "Completed", "Cancelled"}


def analyze_cost(
    erp_facts: Dict[str, Any],
    *,
    available_allocation_rules: Optional[List[str]] = None,
    case_status: str = "Active",
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Run M4 cost variance & LCV allocation analysis."""
    compacted = compact_erp_facts(erp_facts, task="cost")
    messages = [
        {"role": "system", "content": COST_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Nhiệm vụ: Phân tích chênh lệch dự toán/thực tế, khoản chi cần rà soát và đề xuất cách phân bổ phù hợp dữ liệu nguồn.\n\n"
                f"{wrap_erp_facts(compacted)}"
            ),
        },
    ]

    schema = CostAnalysisOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("business_cost", messages, json_schema=schema, json_mode=True)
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
            "error": str(resp.get("error") or "AI chưa trả được phân tích chi phí hợp lệ."),
        }

    md = parsed["analysis"][:14000].strip()
    allowed_rules = set(
        available_allocation_rules
        if available_allocation_rules is not None
        else (erp_facts.get("available_allocation_rules") or [])
    )
    options: List[Dict[str, str]] = []
    if case_status not in TERMINAL_STATUSES:
        seen = set()
        for raw_opt in (parsed.get("allocation_options") if isinstance(parsed.get("allocation_options"), list) else [])[:4]:
            if not isinstance(raw_opt, dict):
                continue
            rule = str(raw_opt.get("rule") or "").strip()
            if rule in allowed_rules and rule not in seen:
                seen.add(rule)
                options.append({"rule": rule, "reason": str(raw_opt.get("reason") or "")[:1000].strip()})

    return {
        "ok": True,
        "analysis_markdown": md,
        "analysis_html": markdown_to_safe_html(md),
        "allocation_options": options,
        "handling_draft": "",
        "work_items": [],
        "meta": meta,
        "error": "",
    }
