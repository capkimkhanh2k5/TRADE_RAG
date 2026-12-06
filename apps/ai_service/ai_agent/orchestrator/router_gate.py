"""Confidence Gate LLM fallback for Tier-0 routing."""

from __future__ import annotations

import json
import time
from typing import Any, Callable, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task

from .prompts import ROUTER_GATE_SYSTEM_PROMPT

VALID_ROUTES = {"DIRECT_CHAT", "ERP_DATA", "DEEP_RAG", "HYBRID_ERP_RAG"}


class RouterGateOutput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    turn_action: Literal["FOLLOW_UP", "NEW_QUESTION"]
    route: Literal["DIRECT_CHAT", "ERP_DATA", "DEEP_RAG", "HYBRID_ERP_RAG"]
    confidence: float
    need_costing: bool = False
    need_tracking: bool = False
    need_docs_customs: bool = False
    need_warehouse: bool = False
    need_exceptions: bool = False


def evaluate_router_gate(
    *,
    message: str,
    case_id: Optional[str],
    working_state: Dict[str, Any],
    recent_turns: List[Dict[str, str]],
    forced_action: Optional[str] = None,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Disambiguate route when Quyet-1.0-Small confidence is below threshold or offline."""
    user_payload = {
        "case_id": case_id,
        "active_question": sanitize_untrusted_text(working_state.get("active_question", ""), max_chars=400),
        "pending_questions": [sanitize_untrusted_text(q, max_chars=250) for q in (working_state.get("pending_questions") or [])[:5]],
        "recent_turns": recent_turns[-4:],
        "user_message": sanitize_untrusted_text(message, max_chars=800),
    }
    messages = [
        {"role": "system", "content": ROUTER_GATE_SYSTEM_PROMPT},
        {"role": "user", "content": f"<erp_facts>\n{json.dumps(user_payload, ensure_ascii=False)}\n</erp_facts>"},
    ]
    t0 = time.perf_counter()
    schema = RouterGateOutput.model_json_schema()
    res = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("router_gate", messages, json_schema=schema, json_mode=True)
    )
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    meta = {
        "model": str((res or {}).get("model") or ""),
        "provider": str((res or {}).get("provider") or ""),
        "elapsed_ms": float((res or {}).get("elapsed_ms") or elapsed_ms),
        "fallback_used": bool((res or {}).get("fallback_used")),
    }
    if not res or not res.get("success"):
        return {"ok": False, "result": None, "error": str((res or {}).get("error") or "router_gate failed"), "meta": meta}

    parsed = parse_json_object(res.get("content", ""))
    if not parsed or parsed.get("route") not in VALID_ROUTES:
        return {"ok": False, "result": None, "error": "Invalid router gate JSON", "meta": meta}

    turn_action = forced_action or (
        parsed.get("turn_action") if parsed.get("turn_action") in {"FOLLOW_UP", "NEW_QUESTION"} else "NEW_QUESTION"
    )
    conf = float(parsed.get("confidence") or 0.85)
    return {
        "ok": True,
        "result": {
            "router_engine": f"llm_gate({meta['provider']}/{meta['model']})",
            "turn_action": turn_action,
            "turn_confidence": conf,
            "route": parsed["route"],
            "route_confidence": conf,
            "route_probs": {parsed["route"]: conf},
            "sub_tools": {
                "need_costing": bool(parsed.get("need_costing")),
                "need_tracking": bool(parsed.get("need_tracking")),
                "need_docs_customs": bool(parsed.get("need_docs_customs")),
                "need_warehouse": bool(parsed.get("need_warehouse")),
                "need_exceptions": bool(parsed.get("need_exceptions")),
            },
            "fallback_used": True,
            "elapsed_ms": meta["elapsed_ms"],
        },
        "error": "",
        "meta": meta,
    }
