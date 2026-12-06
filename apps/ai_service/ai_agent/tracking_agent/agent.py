"""Control Tower Shipment Risk & DEM/DET Advisor runner."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import compact_erp_facts, wrap_erp_facts
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html

from .prompt import TRACKING_SYSTEM_PROMPT
from .schema import TrackingAnalysisOutput

_VALID_URGENCIES = {"Low", "Medium", "High", "Urgent"}


def _build_deterministic_fallback(facts: Dict[str, Any]) -> Dict[str, Any]:
    pred = facts.get("predictive_delay") or {}
    guard = facts.get("free_time_guardian") or {}
    ship = facts.get("shipment") or {}
    delay_days = pred.get("predicted_delay_days", ship.get("delay_days", 0))
    risk_level = pred.get("risk_level", "Low")
    guard_msg = guard.get("message") or "Chưa có cảnh báo miễn lưu bãi."
    reasons = [str(r) for r in (pred.get("reasons") or []) if r]
    reasons_md = "\n".join(f"- {r}" for r in reasons) if reasons else "- Hành trình đang theo dõi bình thường."

    md = (
        f"## Đánh giá rủi ro hành trình & DEM/DET\n"
        f"- Vận đơn: **{ship.get('name') or 'N/A'}** ({ship.get('carrier') or 'Chưa rõ hãng vận tải'})\n"
        f"- Dự báo trễ: **{delay_days} ngày** (Mức rủi ro: **{risk_level}**)\n"
        f"- Miễn lưu bãi/cont: {guard_msg}\n\n"
        f"## Tín hiệu ghi nhận\n{reasons_md}"
    )
    return {
        "analysis_markdown": md,
        "analysis_html": markdown_to_safe_html(md),
        "risk_summary": f"Dự báo trễ {delay_days} ngày ({risk_level}). {guard_msg}",
        "recommended_actions": [],
        "partner_message_draft": "",
    }


def analyze_tracking_risk(
    shipment_facts: Dict[str, Any],
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Run Control Tower Shipment Risk & DEM/DET advisory on deterministic guardian facts."""
    compacted = compact_erp_facts(shipment_facts, task="tracking")
    messages = [
        {"role": "system", "content": TRACKING_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Nhiệm vụ: Phân tích rủi ro chậm trễ hành trình, hạn miễn lưu DEM/DET, tác động dây chuyền và đề xuất hành động xử lý.\n\n"
                f"{wrap_erp_facts(compacted)}"
            ),
        },
    ]

    schema = TrackingAnalysisOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("tracking_analyze", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }

    parsed = parse_json_object(resp.get("content", "")) if resp and resp.get("success") else None
    if not parsed or not isinstance(parsed.get("analysis"), str) or not parsed["analysis"].strip():
        fb = _build_deterministic_fallback(compacted)
        return {
            "ok": False,
            **fb,
            "meta": meta,
            "error": str((resp or {}).get("error") or "AI chưa trả được phân tích rủi ro vận tải hợp lệ."),
        }

    md = parsed["analysis"][:12000].strip()
    risk_summary = str(parsed.get("risk_summary") or "").strip()[:600]
    actions: List[Dict[str, str]] = []
    raw_actions = parsed.get("recommended_actions")
    if isinstance(raw_actions, list):
        for act in raw_actions[:6]:
            if not isinstance(act, dict):
                continue
            title = str(act.get("title") or "").strip()[:160]
            if not title:
                continue
            urgency = str(act.get("urgency") or "Medium").strip()
            if urgency not in _VALID_URGENCIES:
                urgency = "Medium"
            actions.append(
                {
                    "title": title,
                    "owner_role": str(act.get("owner_role") or "Vận tải").strip()[:80],
                    "urgency": urgency,
                    "rationale": str(act.get("rationale") or "").strip()[:400],
                }
            )

    draft = str(parsed.get("partner_message_draft") or "").strip()[:2000]
    return {
        "ok": True,
        "analysis_markdown": md,
        "analysis_html": markdown_to_safe_html(md),
        "risk_summary": risk_summary,
        "recommended_actions": actions,
        "partner_message_draft": draft,
        "meta": meta,
        "error": "",
    }
