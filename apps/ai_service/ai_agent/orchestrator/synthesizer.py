"""Chat response synthesis for DIRECT_CHAT, ERP_DATA, and HYBRID_ERP_RAG."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import compact_erp_facts, sanitize_untrusted_text, wrap_erp_facts
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html

from .prompts import (
    DIRECT_CHAT_SYSTEM_PROMPT,
    ERP_DATA_SYSTEM_PROMPT,
    HYBRID_ERP_RAG_SYSTEM_PROMPT,
    MULTI_AGENT_SYSTEM_PROMPT,
)


def _sanitize_history(sliding_window: Optional[List[Dict[str, str]]], limit: int) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for turn in (sliding_window or [])[-limit:]:
        if not isinstance(turn, dict):
            continue
        role = turn.get("role")
        if role not in ("user", "assistant"):
            continue
        out.append({"role": role, "content": sanitize_untrusted_text(turn.get("content") or "", max_chars=1500)})
    return out


def _compact_specialist_reports(reports: Optional[List[Dict[str, Any]]]) -> str:
    """Sanitize and compact domain specialist outputs into a bounded JSON block."""
    cleaned: List[Dict[str, Any]] = []
    for rep in (reports or [])[:4]:
        if not isinstance(rep, dict):
            continue
        item: Dict[str, Any] = {
            "agent": sanitize_untrusted_text(str(rep.get("agent") or ""), max_chars=60),
            "label_vi": sanitize_untrusted_text(str(rep.get("label_vi") or ""), max_chars=80),
        }
        if rep.get("summary"):
            item["summary"] = sanitize_untrusted_text(str(rep["summary"]), max_chars=500)
        if rep.get("analysis_text"):
            item["analysis_text"] = sanitize_untrusted_text(str(rep["analysis_text"]), max_chars=2500)
        if isinstance(rep.get("key_findings"), dict):
            item["key_findings"] = {
                str(k)[:50]: sanitize_untrusted_text(str(v), max_chars=400)
                for k, v in rep["key_findings"].items()
                if v is not None and str(v).strip()
            }
        if rep.get("partner_message_draft"):
            item["partner_message_draft"] = sanitize_untrusted_text(str(rep["partner_message_draft"]), max_chars=800)
        if isinstance(rep.get("recommended_actions"), list) and rep["recommended_actions"]:
            item["recommended_actions"] = [
                {
                    k: sanitize_untrusted_text(str(a.get(k) or ""), max_chars=240)
                    for k in ("urgency", "priority", "owner_role", "department", "title", "action_title", "rationale", "reason", "label")
                    if a.get(k)
                }
                for a in rep["recommended_actions"][:6]
                if isinstance(a, dict)
            ]
        if isinstance(rep.get("missing_or_recommended"), list) and rep["missing_or_recommended"]:
            item["missing_or_recommended"] = [
                {
                    k: sanitize_untrusted_text(str(r.get(k) or ""), max_chars=220)
                    for k in ("priority", "document_code", "document_name", "reason")
                    if r.get(k)
                }
                for r in rep["missing_or_recommended"][:10]
                if isinstance(r, dict)
            ]
        if isinstance(rep.get("items"), list) and rep["items"]:
            item["items"] = [
                {
                    k: sanitize_untrusted_text(str(it.get(k) or ""), max_chars=260)
                    for k in ("commercial_name", "item_code", "standardized_description_vi", "standardized_description_en")
                    if it.get(k)
                }
                for it in rep["items"][:8]
                if isinstance(it, dict)
            ]
        cleaned.append(item)
    payload = json.dumps(cleaned, ensure_ascii=False, default=str)
    return f"<specialist_reports>\n{payload}\n</specialist_reports>"


def synthesize_chat(
    *,
    branch: str,
    query: str,
    erp_facts: Optional[Dict[str, Any]] = None,
    deep_rag_result: Optional[Dict[str, Any]] = None,
    specialist_reports: Optional[List[Dict[str, Any]]] = None,
    sliding_window: Optional[List[Dict[str, str]]] = None,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Synthesize a Vietnamese Copilot response for the selected branch."""
    safe_query = sanitize_untrusted_text(query, max_chars=2000)

    if branch == "DIRECT_CHAT":
        task = "chat_direct"
        messages = [
            {"role": "system", "content": DIRECT_CHAT_SYSTEM_PROMPT},
            *_sanitize_history(sliding_window, 6),
            {"role": "user", "content": safe_query},
        ]
    elif branch == "ERP_DATA":
        task = "chat_erp"
        compacted = compact_erp_facts(erp_facts or {}, task="chat_erp")
        messages = [
            {"role": "system", "content": ERP_DATA_SYSTEM_PROMPT},
            *_sanitize_history(sliding_window, 4),
            {
                "role": "user",
                "content": f"Câu hỏi người dùng: {safe_query}\n\n{wrap_erp_facts(compacted)}",
            },
        ]
    elif branch == "MULTI_AGENT":
        task = "chat_multi_agent"
        parts = [f"Câu hỏi người dùng: {safe_query}"]
        if erp_facts:
            compacted = compact_erp_facts(erp_facts, task="chat_erp")
            parts.append(wrap_erp_facts(compacted))
        parts.append(_compact_specialist_reports(specialist_reports))
        messages = [
            {"role": "system", "content": MULTI_AGENT_SYSTEM_PROMPT},
            *_sanitize_history(sliding_window, 4),
            {"role": "user", "content": "\n\n".join(parts)},
        ]
    else:  # HYBRID_ERP_RAG
        task = "chat_hybrid"
        compacted_erp = compact_erp_facts(erp_facts or {}, task="chat_hybrid")
        rag_block = json.dumps(deep_rag_result or {}, ensure_ascii=False, default=str)
        user_parts = [
            f"Câu hỏi người dùng: {safe_query}",
            wrap_erp_facts(compacted_erp),
            f"<deep_rag_result>\n{rag_block}\n</deep_rag_result>",
        ]
        if specialist_reports:
            user_parts.append(_compact_specialist_reports(specialist_reports))
        messages = [
            {"role": "system", "content": HYBRID_ERP_RAG_SYSTEM_PROMPT},
            *_sanitize_history(sliding_window, 4),
            {"role": "user", "content": "\n\n".join(user_parts)},
        ]

    resp = llm_fn(task, messages) if llm_fn is not None else complete_task(task, messages)
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    if not resp or not resp.get("success") or not str(resp.get("content") or "").strip():
        return {
            "ok": False,
            "content_markdown": "",
            "content_html": "",
            "error": str((resp or {}).get("error") or "LLM synthesis failed"),
            "meta": meta,
        }

    md = str(resp["content"]).strip()
    return {
        "ok": True,
        "content_markdown": md,
        "content_html": markdown_to_safe_html(md),
        "error": "",
        "meta": meta,
    }
