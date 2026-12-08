"""Core runtime utilities for ai-agent-service (zero Frappe dependency)."""

from .context_compactor import compact_erp_facts, sanitize_untrusted_text, wrap_erp_facts
from .json_utils import parse_json_object
from .llm_gateway import complete_task
from .markdown_renderer import markdown_to_safe_html
from .settings import (
    TASK_PROFILES,
    TaskProfile,
    get_service_settings,
    resolve_cliproxy_models,
    resolve_task_models,
)

__all__ = [
    "TASK_PROFILES",
    "TaskProfile",
    "compact_erp_facts",
    "complete_task",
    "get_service_settings",
    "markdown_to_safe_html",
    "parse_json_object",
    "resolve_cliproxy_models",
    "resolve_task_models",
    "sanitize_untrusted_text",
    "wrap_erp_facts",
]
