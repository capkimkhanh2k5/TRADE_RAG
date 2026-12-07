"""Token-usage telemetry for centralized AI Agents."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger("ai_service.ai_agent")


def record_ai_usage(
    task: str,
    model: str = "",
    usage: Optional[Dict[str, Any]] = None,
    *,
    case_id: str = "",
) -> Dict[str, Any]:
    """Log structured token usage for per-task / per-tenant cost tracking."""
    u = usage or {}
    entry = {
        "task": task,
        "model": model or "unknown",
        "case_id": case_id,
        "prompt_tokens": int(u.get("prompt_tokens") or 0),
        "completion_tokens": int(u.get("completion_tokens") or 0),
        "total_tokens": int(u.get("total_tokens") or 0),
    }
    if entry["total_tokens"] > 0 or model:
        logger.info(
            "[AI-Agent] task=%s model=%s case=%s tokens=%d (in=%d, out=%d)",
            entry["task"],
            entry["model"],
            entry["case_id"] or "-",
            entry["total_tokens"],
            entry["prompt_tokens"],
            entry["completion_tokens"],
        )
    return entry
