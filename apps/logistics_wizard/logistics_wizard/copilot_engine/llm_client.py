"""Compatibility shim delegating pure helpers to ai_service.core; zero direct LLM HTTP calls."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .agent_client import _ensure_ai_service_on_path

_ensure_ai_service_on_path()

from core.json_utils import parse_json_object  # noqa: E402
from core.markdown_renderer import markdown_to_safe_html  # noqa: E402
from core.settings import get_service_settings, resolve_cliproxy_models  # noqa: E402


def _resolve_cliproxy_credentials(fast: bool = False) -> Tuple[str, str, List[str]]:
    """Preserve legacy helper signature for existing tests while reading centralized settings."""
    settings = get_service_settings()
    return settings.cliproxy_base_url, settings.cliproxy_api_key, resolve_cliproxy_models(fast=fast)


def chat_completion(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.2,
    max_tokens: Optional[int] = None,
    timeout: int = 35,
    json_mode: bool = False,
    fast: bool = False,
) -> Dict[str, Any]:
    """Deprecated in logistics_wizard; callers should use agent_client -> ai-agent-service."""
    return {
        "success": False,
        "content": "",
        "error": "Direct chat_completion in logistics_wizard is retired; use ai-agent-service endpoints.",
    }


__all__ = [
    "_resolve_cliproxy_credentials",
    "chat_completion",
    "markdown_to_safe_html",
    "parse_json_object",
]
