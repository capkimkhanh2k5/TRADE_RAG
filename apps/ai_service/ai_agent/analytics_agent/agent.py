"""Analytics AI Agent runner (NLQ structured planner + result summarizer)."""

from __future__ import annotations

import json
from datetime import date
from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html

from .prompt import ANALYTICS_PLAN_PROMPT, ANALYTICS_SUMMARIZE_PROMPT
from .schema import NlqQueryPlan, validate_and_sanitize_plan


def plan_nlq_query(
    question: str,
    today_iso: str = "",
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Convert a natural-language management question into a strictly whitelisted ORM query plan."""
    clean_q = sanitize_untrusted_text(question, max_chars=800).strip()
    if not clean_q:
        return {
            "ok": False,
            "query_plan": validate_and_sanitize_plan({"supported": False, "unsupported_reason": "Câu hỏi trống."}),
            "meta": {},
            "error": "Empty question",
        }

    ref_date = (today_iso or "").strip() or date.today().isoformat()
    messages = [
        {"role": "system", "content": ANALYTICS_PLAN_PROMPT},
        {
            "role": "user",
            "content": (
                f"Ngày tham chiếu hiện tại: {ref_date}\n"
                f"<document_text>\nCâu hỏi quản trị: {clean_q}\n</document_text>"
            ),
        },
    ]

    schema = NlqQueryPlan.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("analytics_plan", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    if not resp or not resp.get("success") or not resp.get("content"):
        return {
            "ok": False,
            "query_plan": {"supported": False, "unsupported_reason": "Không kết nối được mô hình lập kế hoạch truy vấn."},
            "meta": meta,
            "error": str((resp or {}).get("error") or "analytics_plan failed"),
        }

    parsed = parse_json_object(resp["content"])
    if not parsed:
        return {
            "ok": False,
            "query_plan": {"supported": False, "unsupported_reason": "Không phân tích được JSON kế hoạch truy vấn."},
            "meta": meta,
            "error": "Invalid analytics plan JSON",
        }

    sanitized_plan = validate_and_sanitize_plan(parsed)
    return {
        "ok": True,
        "query_plan": sanitized_plan,
        "meta": meta,
        "error": "" if sanitized_plan.get("supported") else str(sanitized_plan.get("unsupported_reason") or ""),
    }


def _render_fallback_markdown(
    question: str,
    query_plan: Dict[str, Any],
    rows: List[Dict[str, Any]],
    summary_stats: Dict[str, Any],
) -> str:
    doctype = query_plan.get("doctype") or "ERPNext"
    total = summary_stats.get("total_matched", len(rows))
    lines = [f"### Kết quả thống kê ({doctype})", f"- Tổng số bản ghi khớp điều kiện: **{total}**"]

    aggregates = summary_stats.get("aggregates") or {}
    for key, val in aggregates.items():
        lines.append(f"- {key}: **{val}**")

    groups = summary_stats.get("groups") or []
    preview_rows = groups[:15] if groups else rows[:15]
    if preview_rows:
        cols = list(preview_rows[0].keys())[:6]
        lines.append("")
        lines.append("| " + " | ".join(str(c) for c in cols) + " |")
        lines.append("| " + " | ".join("---" for _ in cols) + " |")
        for row in preview_rows:
            vals = [str(row.get(c, "")).replace("|", "/")[:60] for c in cols]
            lines.append("| " + " | ".join(vals) + " |")
    else:
        lines.append("- Không có bản ghi nào phù hợp bộ lọc hiện tại.")
    return "\n".join(lines)


def summarize_nlq_results(
    question: str,
    query_plan: Dict[str, Any],
    rows: List[Dict[str, Any]],
    summary_stats: Optional[Dict[str, Any]] = None,
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Summarize safe ORM query results into concise Vietnamese Markdown and safe HTML."""
    stats = dict(summary_stats or {})
    compact_payload = {
        "question": sanitize_untrusted_text(question, max_chars=500),
        "doctype": query_plan.get("doctype", ""),
        "intent_summary": query_plan.get("intent_summary", ""),
        "summary_stats": stats,
        "rows_preview": rows[:25],
    }
    messages = [
        {"role": "system", "content": ANALYTICS_SUMMARIZE_PROMPT},
        {
            "role": "user",
            "content": f"<erp_facts>\n{json.dumps(compact_payload, ensure_ascii=False, default=str)}\n</erp_facts>",
        },
    ]
    resp = (
        llm_fn(messages)
        if llm_fn is not None
        else complete_task("analytics_summarize", messages)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    if resp and resp.get("success") and str(resp.get("content") or "").strip():
        md = str(resp["content"])[:14000].strip()
        fallback = False
    else:
        md = _render_fallback_markdown(question, query_plan, rows, stats)
        fallback = True

    return {
        "ok": True,
        "summary_markdown": md,
        "summary_html": markdown_to_safe_html(md),
        "fallback_used": fallback,
        "meta": meta,
        "error": "",
    }
