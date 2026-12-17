"""Centralized model tiers, task profiles, and provider credentials for ai-agent-service."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

_AI_SERVICE_ROOT = Path(__file__).resolve().parents[1]
_LOCAL_ENV_CANDIDATES = (
    _AI_SERVICE_ROOT / "ai_rag/config/cliproxyapi/local/credentials.env",
    Path("/app/ai_rag/config/cliproxyapi/local/credentials.env"),
    Path("/home/frappe/frappe-bench/ai_service/ai_rag/config/cliproxyapi/local/credentials.env"),
)


@dataclass(frozen=True)
class TaskProfile:
    """Execution profile for a single AI task."""

    tier: str  # "fast" | "balanced" | "deep"
    temperature: float
    max_output_tokens: Optional[int]
    per_attempt_timeout_s: float
    total_deadline_s: float


TASK_PROFILES: Dict[str, TaskProfile] = {
    "business_cost": TaskProfile("balanced", 0.1, 2000, 22.0, 36.0),
    "business_warehouse": TaskProfile("balanced", 0.1, 2000, 22.0, 36.0),
    "business_exception": TaskProfile("balanced", 0.1, 2000, 22.0, 36.0),
    "case_digest": TaskProfile("fast", 0.1, 450, 6.0, 8.0),
    "case_onboarding": TaskProfile("balanced", 0.1, 1000, 15.0, 25.0),
    "doc_ocr": TaskProfile("balanced", 0.1, 1000, 15.0, 25.0),
    "chat_direct": TaskProfile("fast", 0.3, 600, 12.0, 20.0),
    "chat_erp": TaskProfile("balanced", 0.1, 1000, 20.0, 34.0),
    "chat_multi_agent": TaskProfile("balanced", 0.1, 1800, 22.0, 34.0),
    "chat_hybrid": TaskProfile("deep", 0.1, None, 22.0, 35.0),
    "router_gate": TaskProfile("fast", 0.0, 250, 8.0, 12.0),
    "hs_rerank": TaskProfile("fast", 0.1, 700, 10.0, 15.0),
    "hs_compare": TaskProfile("fast", 0.1, 1400, 14.0, 20.0),
    "analytics_plan": TaskProfile("fast", 0.0, 900, 12.0, 24.0),
    "analytics_summarize": TaskProfile("fast", 0.1, 1400, 12.0, 20.0),
    "tracking_analyze": TaskProfile("balanced", 0.1, 1600, 22.0, 36.0),
    "cost_invoice_parse": TaskProfile("balanced", 0.0, 1400, 22.0, 36.0),
    "doc_checklist_advise": TaskProfile("balanced", 0.1, 1400, 22.0, 36.0),
    "customs_draft_desc": TaskProfile("balanced", 0.1, 1400, 22.0, 36.0),
}


@dataclass(frozen=True)
class ServiceSettings:
    """Resolved runtime settings for ai-agent-service."""

    service_token: str
    cliproxy_base_url: str
    cliproxy_api_key: str
    groq_base_url: str
    groq_api_keys: Tuple[str, ...]
    groq_models: Tuple[str, ...]
    default_total_deadline_s: float


def _read_key_from_env_file(path: Path, key_name: str) -> str:
    if not path.is_file():
        return ""
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            k, v = stripped.split("=", 1)
            if k.strip() == key_name:
                return v.strip().strip('"').strip("'")
    except Exception:
        return ""
    return ""


def _parse_groq_keys(raw: str) -> Tuple[str, ...]:
    cleaned = (raw or "").strip()
    if not cleaned:
        return ()
    if cleaned.startswith("["):
        try:
            items = json.loads(cleaned)
            if isinstance(items, list):
                return tuple(dict.fromkeys(str(k).strip() for k in items if str(k).strip()))
        except Exception:
            pass
    parts = re.split(r"[,;\s]+", cleaned)
    return tuple(dict.fromkeys(p.strip() for p in parts if p.strip()))


def _dedupe(items: List[str]) -> List[str]:
    return [m for m in dict.fromkeys(x.strip() for x in items if x and x.strip())]


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def resolve_cliproxy_models(*, fast: bool = False) -> List[str]:
    """Compatibility helper matching legacy fast/deep 2-tier CLIProxyAPI order."""
    primary = (os.getenv("CLIPROXYAPI_MODEL") or "gemini-4-hydrogen-high").strip()
    fallback = (os.getenv("CLIPROXYAPI_FALLBACK_MODEL") or "gemini-3.8-flash-tiered").strip()
    if fast:
        fast_primary = (os.getenv("COPILOT_FAST_LLM_MODEL") or "gemini-3.1-flash-lite").strip()
        fast_secondary = (
            os.getenv("COPILOT_FAST_LLM_FALLBACK_MODEL")
            or os.getenv("COPILOT_FAST_LLM_FALLBACK")
            or "gemini-3-flash"
        ).strip()
        return _dedupe([fast_primary, fast_secondary, "gemini-3.5-flash-lite", primary, fallback])
    return _dedupe([primary, fallback])


def resolve_task_models(task: str, *, fast: Optional[bool] = None) -> Dict[str, object]:
    """Resolve ordered CLIProxyAPI + Groq model chain and reasoning effort for a task."""
    profile = TASK_PROFILES.get(task) or TaskProfile("balanced", 0.1, 1000, 15.0, 30.0)
    tier = "fast" if fast is True else ("deep" if fast is False and profile.tier == "deep" else profile.tier)

    fast_primary = (os.getenv("COPILOT_FAST_LLM_MODEL") or "gemini-3.5-flash-lite").strip()
    fast_secondary = (
        os.getenv("COPILOT_FAST_LLM_FALLBACK_MODEL")
        or os.getenv("COPILOT_FAST_LLM_FALLBACK")
        or "gemini-3.1-flash-lite"
    ).strip()
    deep_primary = (os.getenv("CLIPROXYAPI_MODEL") or "gemini-4-hydrogen-high").strip()
    deep_fallback = (os.getenv("CLIPROXYAPI_FALLBACK_MODEL") or "gemini-3.8-flash-tiered").strip()
    balanced_primary = (
        os.getenv("AI_AGENT_BALANCED_MODEL")
        or os.getenv("CLIPROXYAPI_FALLBACK_MODEL")
        or "gemini-3.8-flash-tiered"
    ).strip()

    if tier == "fast":
        cli_models = [fast_primary, fast_secondary]
        effort = (os.getenv("COPILOT_FAST_REASONING_EFFORT") or "low").strip()
    elif tier == "balanced":
        cli_models = [balanced_primary, fast_primary, fast_secondary]
        effort = (os.getenv("AI_AGENT_BALANCED_REASONING_EFFORT") or "medium").strip()
    else:
        cli_models = [deep_primary, deep_fallback, fast_primary]
        effort = (os.getenv("CLIPROXYAPI_REASONING_EFFORT") or "high").strip()

    if task == "hs_rerank":
        hs_override = (os.getenv("HS_ADVISOR_LLM_MODEL") or "").strip()
        if hs_override:
            cli_models = [hs_override, *cli_models]

    task_env_key = f"AI_TASK_{task.upper()}_MODEL"
    task_override = (os.getenv(task_env_key) or "").strip()
    if task_override:
        cli_models = [task_override, *cli_models]

    groq_enabled = _env_flag("AI_ENABLE_GROQ_FALLBACK", False)
    groq_m1 = (os.getenv("GROQ_MODEL") or "qwen/qwen3.8-27b").strip()
    groq_m2 = (os.getenv("GROQ_FALLBACK_MODEL") or "openai/gpt-oss-20b").strip()

    return {
        "task": task,
        "tier": tier,
        "reasoning_effort": effort,
        "cliproxy_models": _dedupe(cli_models),
        "groq_models": _dedupe([groq_m1, groq_m2]) if groq_enabled else [],
        "profile": profile,
    }


def get_service_settings() -> ServiceSettings:
    """Load current runtime credentials and service policy from environment."""
    cli_base = (os.getenv("CLIPROXYAPI_BASE_URL") or "http://cliproxyapi:8317/v1").rstrip("/")
    cli_key = (os.getenv("CLIPROXYAPI_API_KEY") or "").strip()
    if not cli_key:
        for candidate in _LOCAL_ENV_CANDIDATES:
            cli_key = _read_key_from_env_file(candidate, "CLIPROXYAPI_CLIENT_API_KEY")
            if cli_key:
                break

    groq_enabled = _env_flag("AI_ENABLE_GROQ_FALLBACK", False)
    groq_keys = (
        _parse_groq_keys(os.getenv("GROQ_API_KEYS") or os.getenv("GROQ_API_KEY") or "")
        if groq_enabled
        else ()
    )
    groq_m1 = (os.getenv("GROQ_MODEL") or "qwen/qwen3.8-27b").strip()
    groq_m2 = (os.getenv("GROQ_FALLBACK_MODEL") or "openai/gpt-oss-20b").strip()

    try:
        deadline = float(os.getenv("AI_AGENT_TOTAL_DEADLINE_S") or "30.0")
    except ValueError:
        deadline = 30.0

    return ServiceSettings(
        service_token=(os.getenv("AI_AGENT_SERVICE_TOKEN") or "lw-internal-agent-v1").strip(),
        cliproxy_base_url=cli_base,
        cliproxy_api_key=cli_key,
        groq_base_url="https://api.groq.com/openai/v1",
        groq_api_keys=groq_keys,
        groq_models=tuple(_dedupe([groq_m1, groq_m2])) if groq_enabled else (),
        default_total_deadline_s=max(2.0, deadline),
    )
