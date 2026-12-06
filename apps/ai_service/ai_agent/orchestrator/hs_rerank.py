"""Bounded LLM HS rerank & Vietnamese GIR explanation constrained to retrieved candidates."""

from __future__ import annotations

import re
from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task

from .prompts import HS_RERANK_SYSTEM_PROMPT


def _normalize_hs(code: str) -> str:
    return re.sub(r"[^0-9]", "", str(code or ""))


def rerank_hs_candidates(
    *,
    raw_query: str,
    candidates: List[Dict[str, Any]],
    legal_notes: List[Dict[str, Any]],
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Pick the best HS code strictly from retrieved candidates with GIR rationale."""
    if not candidates:
        return {"ok": False, "result": None, "error": "No HS candidates provided", "meta": {}}

    allowed_codes = [str(c["hs_code"]) for c in candidates if c.get("hs_code")]
    if not allowed_codes:
        return {"ok": False, "result": None, "error": "No valid HS codes", "meta": {}}

    cand_lines = "\n".join(
        f"- {c['hs_code']} | {sanitize_untrusted_text(c.get('full_hierarchy_path', ''), max_chars=220)}"
        for c in candidates
    )
    note_lines = "\n".join(
        f"- {n.get('id', '')}: {sanitize_untrusted_text(n.get('text', ''), max_chars=180)}"
        for n in legal_notes[:4]
    ) or "(Áp dụng Quy tắc tổng quát GIR 1 và GIR 6 theo TT31/2022/TT-BTC)"

    schema = {
        "type": "object",
        "properties": {
            "selected_hs_code": {"type": "string", "enum": allowed_codes},
            "confidence_score": {"type": "number"},
            "gir_rationale_vi": {"type": "string"},
            "specialist_check_points": {
                "type": "array",
                "items": {"type": "string"},
            },
        },
        "required": ["selected_hs_code", "confidence_score", "gir_rationale_vi", "specialist_check_points"],
        "additionalProperties": False,
    }
    messages = [
        {"role": "system", "content": HS_RERANK_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"<document_text>\nMô tả hàng hóa: {sanitize_untrusted_text(raw_query, max_chars=600)}\n\n"
                f"Ứng viên HS truy xuất từ RAG:\n{cand_lines}\n\n"
                f"Chú giải pháp lý liên quan:\n{note_lines}\n</document_text>"
            ),
        },
    ]

    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("hs_rerank", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    if not resp or not resp.get("success"):
        return {"ok": False, "result": None, "error": str((resp or {}).get("error") or "hs_rerank failed"), "meta": meta}

    parsed = parse_json_object(resp.get("content") or "")
    if not parsed:
        return {"ok": False, "result": None, "error": "Invalid HS rerank JSON", "meta": meta}

    selected = _normalize_hs(str(parsed.get("selected_hs_code") or ""))
    if selected not in allowed_codes:
        return {"ok": False, "result": None, "error": "Selected HS code outside candidate set", "meta": meta}

    conf = float(parsed.get("confidence_score") or 0)
    if 0 < conf <= 1.0:
        conf *= 100.0
    conf = round(max(40.0, min(95.0, conf or 80.0)), 1)
    return {
        "ok": True,
        "result": {
            "selected_hs_code": selected,
            "confidence_score": conf,
            "gir_rationale_vi": str(parsed.get("gir_rationale_vi") or "").strip(),
            "specialist_check_points": [str(x) for x in (parsed.get("specialist_check_points") or [])[:4]],
            "model": meta["model"],
            "elapsed_ms": round(meta["elapsed_ms"], 1),
        },
        "error": "",
        "meta": meta,
    }
