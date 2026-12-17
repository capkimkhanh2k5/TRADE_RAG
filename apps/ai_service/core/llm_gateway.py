"""Unified LLM Gateway with total deadline budget, json_schema fallback, and Groq multi-key rotation."""

from __future__ import annotations

import logging
import time
from typing import Any, Callable, Dict, List, Optional

import requests

from .settings import get_service_settings, resolve_task_models

logger = logging.getLogger("ai_service.core.llm_gateway")


def _default_post(url: str, *, headers: Dict[str, str], json: Dict[str, Any], timeout: float) -> Any:
    return requests.post(url, headers=headers, json=json, timeout=timeout)


def _extract_content(data: Dict[str, Any]) -> str:
    return (((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()


def _supports_structured_output(model: str) -> bool:
    return not model.startswith("gpt-oss-") and not model.startswith("openai/gpt-oss-")


def complete_task(
    task: str,
    messages: List[Dict[str, str]],
    *,
    json_schema: Optional[Dict[str, Any]] = None,
    json_mode: bool = False,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    deadline_s: Optional[float] = None,
    fast: Optional[bool] = None,
    transport: Optional[Callable[..., Any]] = None,
) -> Dict[str, Any]:
    """Execute an LLM call for a configured task within a strict total deadline."""
    settings = get_service_settings()
    resolved = resolve_task_models(task, fast=fast)
    profile = resolved["profile"]
    cli_models: List[str] = list(resolved["cliproxy_models"])
    groq_models: List[str] = list(resolved["groq_models"])

    effective_temp = profile.temperature if temperature is None else temperature
    effective_max_tokens = profile.max_output_tokens if max_tokens is None else max_tokens
    effective_deadline = float(deadline_s if deadline_s is not None else profile.total_deadline_s)
    per_attempt_cap = float(profile.per_attempt_timeout_s)

    started = time.monotonic()
    deadline = started + effective_deadline
    post_fn = transport or _default_post
    errors: List[str] = []
    primary_model = cli_models[0] if cli_models else (groq_models[0] if groq_models else "")

    def _remaining() -> float:
        return deadline - time.monotonic()

    # 1. Try CLIProxyAPI models
    if settings.cliproxy_api_key:
        headers = {"Authorization": f"Bearer {settings.cliproxy_api_key}", "Content-Type": "application/json"}
        for model in cli_models:
            rem = _remaining()
            if rem < 0.05:
                errors.append("deadline_exceeded")
                break

            schema_modes: List[Optional[Dict[str, Any]]] = []
            if json_schema and _supports_structured_output(model):
                schema_modes.append(
                    {
                        "type": "json_schema",
                        "json_schema": {
                            "name": f"{task}_response",
                            "strict": True,
                            "schema": json_schema,
                        },
                    }
                )
                schema_modes.append({"type": "json_object"})
            elif (json_mode or json_schema) and _supports_structured_output(model):
                schema_modes.append({"type": "json_object"})
            else:
                schema_modes.append(None)

            for fmt in schema_modes:
                rem = _remaining()
                if rem < 0.05:
                    errors.append("deadline_exceeded")
                    break
                payload: Dict[str, Any] = {
                    "model": model,
                    "messages": messages,
                    "temperature": effective_temp,
                }
                if effective_max_tokens is not None and effective_max_tokens > 0:
                    payload["max_tokens"] = effective_max_tokens
                if fmt is not None:
                    payload["response_format"] = fmt
                try:
                    resp = post_fn(
                        f"{settings.cliproxy_base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                        timeout=min(per_attempt_cap, rem),
                    )
                    if resp.status_code == 200:
                        content = _extract_content(resp.json())
                        if content:
                            elapsed_ms = round((time.monotonic() - started) * 1000, 1)
                            logger.info("LLM task=%s provider=cliproxyapi model=%s elapsed_ms=%.1f", task, model, elapsed_ms)
                            return {
                                "success": True,
                                "content": content,
                                "provider": "cliproxyapi",
                                "model": model,
                                "fallback_used": model != primary_model,
                                "elapsed_ms": elapsed_ms,
                            }
                    errors.append(f"cliproxyapi/{model}: HTTP {resp.status_code}")
                    # Retry same model with json_object only if json_schema failed with 400
                    if resp.status_code == 400 and fmt and fmt.get("type") == "json_schema":
                        continue
                    break
                except Exception as exc:
                    errors.append(f"cliproxyapi/{model}: {type(exc).__name__}")
                    break
            if _remaining() < 0.05:
                break

    # 2. Fallback to Groq with multi-key rotation (only when explicitly enabled)
    if settings.groq_api_keys and groq_models and _remaining() >= 0.05:
        for model in groq_models:
            if _remaining() < 0.05:
                errors.append("deadline_exceeded")
                break
            for key_idx, key in enumerate(settings.groq_api_keys):
                rem = _remaining()
                if rem < 0.05:
                    errors.append("deadline_exceeded")
                    break
                headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                payload = {
                    "model": model,
                    "messages": messages,
                    "temperature": effective_temp,
                }
                if effective_max_tokens is not None and effective_max_tokens > 0:
                    payload["max_tokens"] = effective_max_tokens
                if (json_mode or json_schema) and _supports_structured_output(model):
                    payload["response_format"] = {"type": "json_object"}
                try:
                    resp = post_fn(
                        f"{settings.groq_base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                        timeout=min(per_attempt_cap, rem),
                    )
                    if resp.status_code == 200:
                        content = _extract_content(resp.json())
                        if content:
                            elapsed_ms = round((time.monotonic() - started) * 1000, 1)
                            logger.info("LLM task=%s provider=groq model=%s elapsed_ms=%.1f", task, model, elapsed_ms)
                            return {
                                "success": True,
                                "content": content,
                                "provider": "groq",
                                "model": model,
                                "fallback_used": True,
                                "elapsed_ms": elapsed_ms,
                            }
                    errors.append(f"groq/{model}#k{key_idx}: HTTP {resp.status_code}")
                    if resp.status_code in (401, 403, 429):
                        continue
                    break
                except Exception as exc:
                    errors.append(f"groq/{model}#k{key_idx}: {type(exc).__name__}")
                    break

    elapsed_ms = round((time.monotonic() - started) * 1000, 1)
    logger.warning("LLM task=%s failed elapsed_ms=%.1f errors=%s", task, elapsed_ms, "; ".join(errors[:4]))
    return {
        "success": False,
        "content": "",
        "error": "; ".join(errors) or "No LLM credentials configured",
        "elapsed_ms": elapsed_ms,
    }
