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


def synthesize_chat(
    *,
    branch: str,
    query: str,
    erp_facts: Optional[Dict[str, Any]] = None,
    deep_rag_result: Optional[Dict[str, Any]] = None,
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
    else:  # HYBRID_ERP_RAG
        task = "chat_hybrid"
        compacted_erp = compact_erp_facts(erp_facts or {}, task="chat_hybrid")
        rag_block = json.dumps(deep_rag_result or {}, ensure_ascii=False, default=str)
        messages = [
            {"role": "system", "content": HYBRID_ERP_RAG_SYSTEM_PROMPT},
            *_sanitize_history(sliding_window, 4),
            {
                "role": "user",
                "content": (
                    f"Câu hỏi người dùng: {safe_query}\n\n"
                    f"{wrap_erp_facts(compacted_erp)}\n\n"
                    f"<deep_rag_result>\n{rag_block}\n</deep_rag_result>"
                ),
            },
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
