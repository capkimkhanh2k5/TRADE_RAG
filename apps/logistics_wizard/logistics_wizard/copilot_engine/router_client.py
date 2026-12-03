"""Tier-0 Decision Router Client: Quyet-1.0-Small primary + Confidence Gate LLM fallback."""

from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional

import requests

from .llm_client import chat_completion, parse_json_object

logger = logging.getLogger("logistics_wizard.copilot.router")

AI_ROUTER_URL = (os.getenv("AI_ROUTER_URL") or "http://ai-router-service:8002").rstrip("/")
CONFIDENCE_THRESHOLD = float(os.getenv("ROUTER_CONFIDENCE_THRESHOLD", "0.70"))
VALID_ROUTES = {"DIRECT_CHAT", "ERP_DATA", "DEEP_RAG", "HYBRID_ERP_RAG"}

_CASE_RE = re.compile(r"\b(?:IMP|EXP|TC)-\d{4}-\d{3,5}\b", re.IGNORECASE)
_GREETING_RE = re.compile(
    r"^(?:xin chào|chào|hello|hi|hey|cảm ơn|thanks|thank you|bạn là ai|bạn làm được gì|giúp tôi với)\b",
    re.IGNORECASE,
)


def _heuristic_fallback(
    message: str,
    active_question: str,
    pending_questions: List[str],
    forced_action: Optional[str],
) -> Dict[str, Any]:
    q = message.lower().strip()
    is_erp = any(
        k in q
        for k in [
            "chi phí", "landed cost", "lcv", "chênh lệch", "dự toán", "thực tế", "lợi nhuận",
            "tàu", "hành trình", "vận đơn", "eta", "cảng", "chậm", "container", "chứng từ",
            "hồ sơ", "tờ khai", "ngoại lệ", "po ", "so ", "imp-", "exp-", "tc-",
        ]
    ) or bool(_CASE_RE.search(message))
    is_rag = any(
        k in q
        for k in [
            "mã hs", "hs code", "phân loại", "thông tư", "nghị định", "gir", "chú giải",
            "biểu thuế", "thuế suất", "tháo rời", "ckd", "skd", "31/2022", "85/2026",
            "26/2023", "02/2024", "vbhn", "luật hải quan", "áp mã",
        ]
    )

    if is_erp and is_rag:
        route = "HYBRID_ERP_RAG"
    elif is_rag:
        route = "DEEP_RAG"
    elif is_erp:
        route = "ERP_DATA"
    elif _GREETING_RE.match(q) and len(q) < 80:
        route = "DIRECT_CHAT"
    else:
        route = "DIRECT_CHAT"

    turn_action = forced_action or ("FOLLOW_UP" if (active_question and pending_questions and not is_erp) else "NEW_QUESTION")
    if turn_action == "FOLLOW_UP" and pending_questions and route == "DIRECT_CHAT":
        route = "DEEP_RAG"

    return {
        "router_engine": "heuristic_fallback",
        "turn_action": turn_action,
        "turn_confidence": 0.65,
        "route": route,
        "route_confidence": 0.65,
        "route_probs": {route: 0.65},
        "sub_tools": {
            "need_costing": any(k in q for k in ["chi phí", "landed cost", "lcv", "chênh lệch", "giá vốn", "lợi nhuận", "phí"]),
            "need_tracking": any(k in q for k in ["tàu", "hành trình", "vận đơn", "eta", "cảng", "container", "chậm", "tracking"]),
            "need_docs_customs": any(k in q for k in ["chứng từ", "tờ khai", "ngoại lệ", "mặt hàng", "hàng hóa", "sản phẩm"]),
        },
        "fallback_used": True,
        "elapsed_ms": 0.5,
    }


def _llm_gate_fallback(
    message: str,
    case_id: Optional[str],
    working_state: Dict[str, Any],
    recent_turns: List[Dict[str, str]],
    forced_action: Optional[str],
) -> Optional[Dict[str, Any]]:
    """Confidence Gate fallback: ask fast LLM via CLIProxyAPI/Groq to disambiguate route."""
    system_prompt = (
        "Bạn là bộ định tuyến (Router) cho hệ thống Logistics ERPNext + Customs DeepRAG. "
        "CHỈ trả về đúng 1 đối tượng JSON hợp lệ với các trường:\n"
        '- "turn_action": "FOLLOW_UP" hoặc "NEW_QUESTION"\n'
        '- "route": một trong ["DIRECT_CHAT", "ERP_DATA", "DEEP_RAG", "HYBRID_ERP_RAG"]\n'
        '- "confidence": số thực từ 0.0 đến 1.0\n'
        '- "need_costing": boolean (cần dữ liệu chi phí/LCV)\n'
        '- "need_tracking": boolean (cần vận đơn/tàu/ETA/cảng)\n'
        '- "need_docs_customs": boolean (cần chứng từ/tờ khai/mặt hàng/ngoại lệ)\n'
        "Quy tắc:\n"
        "- DIRECT_CHAT: chào hỏi, hỏi cách dùng, không cần DB hay luật.\n"
        "- ERP_DATA: chỉ hỏi dữ liệu nội bộ hồ sơ (chi phí, tàu, ETA, chứng từ, ngoại lệ).\n"
        "- DEEP_RAG: hỏi thuần mã HS, phân loại hàng, Thông tư/Nghị định/GIR/chú giải.\n"
        "- HYBRID_ERP_RAG: vừa cần dữ liệu/mặt hàng của hồ sơ ERPNext vừa cần tra mã HS hoặc luật hải quan.\n"
        "- KHÔNG chọn HYBRID_ERP_RAG hay ERP_DATA nếu case_id=null và câu hỏi không đề cập hồ sơ, vận đơn, chi phí hay chứng từ ERPNext cụ thể (câu hỏi phân loại mã HS hoặc so sánh hàng hóa thuần túy -> DEEP_RAG)."
    )
    user_payload = {
        "case_id": case_id,
        "active_question": working_state.get("active_question", ""),
        "pending_questions": working_state.get("pending_questions", []),
        "recent_turns": recent_turns[-4:],
        "user_message": message,
    }
    t0 = time.perf_counter()
    res = chat_completion(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
        ],
        temperature=0.0,
        max_tokens=220,
        timeout=15,
        json_mode=True,
        fast=True,
    )
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    if not res.get("success"):
        return None
    parsed = parse_json_object(res.get("content", ""))
    if not parsed or parsed.get("route") not in VALID_ROUTES:
        return None

    turn_action = forced_action or (
        parsed.get("turn_action") if parsed.get("turn_action") in {"FOLLOW_UP", "NEW_QUESTION"} else "NEW_QUESTION"
    )
    return {
        "router_engine": f"llm_gate({res.get('provider')}/{res.get('model')})",
        "turn_action": turn_action,
        "turn_confidence": float(parsed.get("confidence") or 0.85),
        "route": parsed["route"],
        "route_confidence": float(parsed.get("confidence") or 0.85),
        "route_probs": {parsed["route"]: float(parsed.get("confidence") or 0.85)},
        "sub_tools": {
            "need_costing": bool(parsed.get("need_costing")),
            "need_tracking": bool(parsed.get("need_tracking")),
            "need_docs_customs": bool(parsed.get("need_docs_customs")),
        },
        "fallback_used": True,
        "elapsed_ms": elapsed_ms,
    }


def route_query(
    *,
    message: str,
    case_id: Optional[str],
    working_state: Dict[str, Any],
    recent_turns: List[Dict[str, str]],
    forced_action: Optional[str] = None,
) -> Dict[str, Any]:
    """Call Quyet-1.0-Small sidecar; fall back to LLM Confidence Gate only when uncertain or unavailable."""
    payload = {
        "message": message,
        "case_id": case_id,
        "active_question": working_state.get("active_question", ""),
        "supplements": working_state.get("supplements", []),
        "pending_questions": working_state.get("pending_questions", []),
        "recent_turns": recent_turns[-4:],
        "forced_action": forced_action,
    }

    quyet_result: Optional[Dict[str, Any]] = None
    try:
        resp = requests.post(f"{AI_ROUTER_URL}/route", json=payload, timeout=12)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("success") and data.get("route") in VALID_ROUTES:
                quyet_result = data
    except Exception as exc:
        logger.warning("ai-router-service unreachable (%s); activating fallback.", exc)

    if quyet_result is not None:
        conf = float(quyet_result.get("route_confidence") or 0.0)
        needs_fb = bool(quyet_result.get("needs_llm_fallback")) or conf < CONFIDENCE_THRESHOLD
        q_lower = (message or "").lower()
        has_case_context = bool(case_id) or bool(_CASE_RE.search(message or ""))
        sub_tools_raw = quyet_result.get("sub_tools") or {}
        any_erp_subtool = any(bool(sub_tools_raw.get(k)) for k in ("need_costing", "need_tracking", "need_docs_customs"))
        has_erp_keyword = any(
            k in q_lower
            for k in (
                "chi phí", "landed cost", "lcv", "chênh lệch", "dự toán", "lợi nhuận",
                "vận đơn", "eta", "hành trình", "container", "chứng từ", "hồ sơ",
                "tờ khai", "ngoại lệ", "nhà cung cấp", "đơn hàng",
            )
        )
        ungrounded_hybrid = (
            quyet_result.get("route") == "HYBRID_ERP_RAG"
            and not has_case_context
            and not any_erp_subtool
            and not has_erp_keyword
        )
        if ungrounded_hybrid:
            needs_fb = True

        if not needs_fb:
            return {
                "router_engine": quyet_result.get("model_id", "chinhnc/Quyet-1.0-Small"),
                "turn_action": quyet_result.get("turn_action", "NEW_QUESTION"),
                "turn_confidence": float(quyet_result.get("turn_confidence") or 1.0),
                "route": quyet_result["route"],
                "route_confidence": conf,
                "route_probs": quyet_result.get("route_probs") or {},
                "sub_tools": sub_tools_raw,
                "sub_tool_probs": quyet_result.get("sub_tool_probs") or {},
                "fallback_used": False,
                "elapsed_ms": float(quyet_result.get("elapsed_ms") or 0.0),
            }

        # Confidence < 0.70 or ungrounded HYBRID_ERP_RAG -> Confidence Gate fallback to LLM
        logger.info(
            "Quyet-1.0-Small gate triggered (conf=%.3f, route=%s, ungrounded_hybrid=%s); running LLM Confidence Gate...",
            conf,
            quyet_result.get("route"),
            ungrounded_hybrid,
        )
        llm_res = _llm_gate_fallback(message, case_id, working_state, recent_turns, forced_action)
        if llm_res:
            llm_res["quyet_initial"] = {
                "route": quyet_result.get("route"),
                "confidence": conf,
                "probs": quyet_result.get("route_probs"),
            }
            return llm_res
        if ungrounded_hybrid:
            return _heuristic_fallback(
                message,
                working_state.get("active_question", ""),
                working_state.get("pending_questions", []),
                forced_action,
            )
        # If LLM gate failed, use Quyet's best guess
        return {
            "router_engine": f"{quyet_result.get('model_id', 'Quyet-1.0-Small')} (low-conf)",
            "turn_action": quyet_result.get("turn_action", "NEW_QUESTION"),
            "turn_confidence": float(quyet_result.get("turn_confidence") or 0.5),
            "route": quyet_result["route"],
            "route_confidence": conf,
            "route_probs": quyet_result.get("route_probs") or {},
            "sub_tools": sub_tools_raw,
            "fallback_used": False,
            "elapsed_ms": float(quyet_result.get("elapsed_ms") or 0.0),
        }

    # Router service unreachable -> LLM gate -> heuristic
    llm_res = _llm_gate_fallback(message, case_id, working_state, recent_turns, forced_action)
    if llm_res:
        return llm_res
    return _heuristic_fallback(
        message,
        working_state.get("active_question", ""),
        working_state.get("pending_questions", []),
        forced_action,
    )
