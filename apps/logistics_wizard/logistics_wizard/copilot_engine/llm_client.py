"""Lightweight OpenAI-compatible LLM client for CLIProxyAPI (primary) + Groq (fallback)."""

from __future__ import annotations

import html
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

logger = logging.getLogger("logistics_wizard.copilot.llm_client")

_LOCAL_ENV_CANDIDATES = [
    Path("/home/frappe/frappe-bench/ai_service/ai_rag/config/cliproxyapi/local/credentials.env"),
    Path(__file__).resolve().parents[4] / "ai_service/ai_rag/config/cliproxyapi/local/credentials.env",
]

_AI_SERVICE_ROOTS = [
    Path("/home/frappe/frappe-bench/ai_service"),
    Path(__file__).resolve().parents[3] / "ai_service",
]


def ensure_ai_service_on_path() -> Optional[Path]:
    """Ensure apps/ai_service (or Docker /home/frappe/frappe-bench/ai_service) is importable."""
    for root in _AI_SERVICE_ROOTS:
        if root.is_dir():
            s = str(root)
            if s not in sys.path:
                sys.path.insert(0, s)
            return root
    return None


def _read_key_from_env_file(path: Path, key_name: str) -> str:
    if not path.is_file():
        return ""
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == key_name:
                return v.strip().strip('"').strip("'")
    except Exception:
        return ""
    return ""


def _resolve_cliproxy_credentials(fast: bool = False) -> Tuple[str, str, List[str]]:
    base_url = (os.getenv("CLIPROXYAPI_BASE_URL") or "http://cliproxyapi:8317/v1").rstrip("/")
    api_key = (os.getenv("CLIPROXYAPI_API_KEY") or "").strip()
    if not api_key:
        for p in _LOCAL_ENV_CANDIDATES:
            api_key = _read_key_from_env_file(p, "CLIPROXYAPI_CLIENT_API_KEY")
            if api_key:
                break
    primary_model = (os.getenv("CLIPROXYAPI_MODEL") or "gemini-4-hydrogen-xhigh").strip()
    fallback_model = (os.getenv("CLIPROXYAPI_FALLBACK_MODEL") or "gemini-3.8-flash-tiered").strip()
    if fast:
        fast_primary = (os.getenv("COPILOT_FAST_LLM_MODEL") or "gemini-3.1-flash-lite").strip()
        fast_secondary = (os.getenv("COPILOT_FAST_LLM_FALLBACK_MODEL") or os.getenv("COPILOT_FAST_LLM_FALLBACK") or "gemini-3-flash").strip()
        candidates = [fast_primary, fast_secondary, "gemini-3.5-flash-lite", primary_model, fallback_model]
    else:
        candidates = [primary_model, fallback_model]
    models = [m for m in dict.fromkeys(candidates) if m]
    return base_url, api_key, models


def _resolve_groq_credentials() -> Tuple[str, List[str], List[str]]:
    raw_keys = (os.getenv("GROQ_API_KEYS") or "").strip()
    keys = [k.strip() for k in raw_keys.split(",") if k.strip()]
    m1 = (os.getenv("GROQ_MODEL") or "qwen/qwen3.8-27b").strip()
    m2 = (os.getenv("GROQ_FALLBACK_MODEL") or "openai/gpt-oss-20b").strip()
    return "https://api.groq.com/openai/v1", keys, [m for m in dict.fromkeys([m1, m2]) if m]


def chat_completion(
    messages: List[Dict[str, str]],
    *,
    temperature: float = 0.2,
    max_tokens: Optional[int] = None,
    timeout: int = 35,
    json_mode: bool = False,
    fast: bool = False,
) -> Dict[str, Any]:
    """Call CLIProxyAPI primary models first, then gracefully fall back to Groq."""
    errors: List[str] = []

    # 1. Try CLIProxyAPI (primary + fallback models)
    cli_base, cli_key, cli_models = _resolve_cliproxy_credentials(fast=fast)
    if cli_key:
        headers = {"Authorization": f"Bearer {cli_key}", "Content-Type": "application/json"}
        for model in cli_models:
            payload: Dict[str, Any] = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
            }
            if max_tokens is not None and max_tokens > 0:
                payload["max_tokens"] = max_tokens
            if json_mode and not model.startswith("gpt-oss-"):
                payload["response_format"] = {"type": "json_object"}
            try:
                resp = requests.post(
                    f"{cli_base}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=timeout,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    content = (
                        ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
                    ).strip()
                    if content:
                        return {
                            "success": True,
                            "content": content,
                            "provider": "cliproxyapi",
                            "model": model,
                            "usage": data.get("usage") or {},
                        }
                errors.append(f"cliproxyapi/{model}: HTTP {resp.status_code}")
            except Exception as exc:
                errors.append(f"cliproxyapi/{model}: {exc}")

    # 2. Fallback to Groq
    groq_base, groq_keys, groq_models = _resolve_groq_credentials()
    if groq_keys:
        headers = {"Authorization": f"Bearer {groq_keys[0]}", "Content-Type": "application/json"}
        for model in groq_models:
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
            }
            if max_tokens is not None and max_tokens > 0:
                payload["max_tokens"] = max_tokens
            if json_mode:
                payload["response_format"] = {"type": "json_object"}
            try:
                resp = requests.post(
                    f"{groq_base}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=timeout,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    content = (
                        ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
                    ).strip()
                    if content:
                        return {
                            "success": True,
                            "content": content,
                            "provider": "groq",
                            "model": model,
                            "usage": data.get("usage") or {},
                        }
                errors.append(f"groq/{model}: HTTP {resp.status_code}")
            except Exception as exc:
                errors.append(f"groq/{model}: {exc}")

    return {"success": False, "content": "", "error": "; ".join(errors) or "No LLM credentials configured"}


def parse_json_object(raw: str) -> Optional[Dict[str, Any]]:
    text = (raw or "").strip()
    if not text:
        return None
    # Strip markdown code fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except Exception:
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            try:
                obj = json.loads(match.group(0))
                return obj if isinstance(obj, dict) else None
            except Exception:
                return None
    return None


def markdown_to_safe_html(text: str) -> str:
    """Convert concise Markdown (headings, bold, inline code, bullet lists) into clean escaped HTML."""
    raw = (text or "").strip()
    if not raw:
        return ""
    lines = raw.splitlines()
    html_parts: List[str] = []
    in_list = False

    def _inline(s: str) -> str:
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        return s

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            continue
        if re.match(r"^[-*•]\s+", stripped):
            if not in_list:
                html_parts.append("<ul>")
                in_list = True
            item_txt = re.sub(r"^[-*•]\s+", "", stripped)
            html_parts.append(f"<li>{_inline(item_txt)}</li>")
        elif re.match(r"^#{1,4}\s+", stripped):
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            heading = re.sub(r"^#{1,4}\s+", "", stripped)
            html_parts.append(f"<p><strong>{_inline(heading)}</strong></p>")
        else:
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            html_parts.append(f"<p>{_inline(stripped)}</p>")

    if in_list:
        html_parts.append("</ul>")
    return "".join(html_parts)
