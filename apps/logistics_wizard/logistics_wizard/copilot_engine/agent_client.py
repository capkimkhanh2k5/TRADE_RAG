"""Single HTTP client connecting logistics_wizard to ai-agent-service (:8003)."""

from __future__ import annotations

import logging
import os
import re
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger("logistics_wizard.copilot.agent_client")

CONTRACT_VERSION = "v1"
_ALLOWED_TAGS = {
    "p", "h3", "h4", "strong", "em", "code", "ul", "ol", "li",
    "br", "hr", "div", "table", "thead", "tbody", "tr", "th", "td", "span",
}
_ALLOWED_ATTRS = {
    "div": {"class"},
    "table": {"class"},
    "span": {"class"},
    "th": {"class"},
    "td": {"class"},
}


class _SafeHTMLSanitizer(HTMLParser):
    """Defense-in-depth Layer-2 HTML allowlist sanitizer."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.parts: List[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        if t in ("script", "style", "iframe", "object", "embed"):
            self._skip_depth += 1
            return
        if self._skip_depth > 0 or t not in _ALLOWED_TAGS:
            return
        allowed = _ALLOWED_ATTRS.get(t, set())
        attr_str = ""
        for k, v in attrs:
            kl = k.lower()
            if kl in allowed and v is not None:
                safe_v = re.sub(r"[^a-zA-Z0-9_\- ]", "", str(v))
                if safe_v:
                    attr_str += f' {kl}="{safe_v}"'
        self.parts.append(f"<{t}{attr_str}>")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style", "iframe", "object", "embed"):
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth > 0 or t not in _ALLOWED_TAGS or t in ("br", "hr"):
            return
        self.parts.append(f"</{t}>")

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            self.parts.append(data)

    def handle_entityref(self, name: str) -> None:
        if self._skip_depth == 0:
            self.parts.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self._skip_depth == 0:
            self.parts.append(f"&#{name};")


def sanitize_agent_html(raw_html: str) -> str:
    """Enforce Layer-2 HTML allowlist on HTML received over the internal network."""
    text = (raw_html or "").strip()
    if not text:
        return ""
    parser = _SafeHTMLSanitizer()
    parser.feed(text)
    parser.close()
    return "".join(parser.parts)


def is_enabled() -> bool:
    return (os.getenv("AI_AGENT_SERVICE_ENABLED") or "1").strip().lower() in ("1", "true", "yes", "on")


def _service_url() -> str:
    return (os.getenv("AI_AGENT_SERVICE_URL") or "http://ai-agent-service:8003").rstrip("/")


def _service_token() -> str:
    return (os.getenv("AI_AGENT_SERVICE_TOKEN") or "lw-internal-agent-v1").strip()


def _post_v1(path: str, payload: Dict[str, Any], *, timeout_s: float) -> Dict[str, Any]:
    if not is_enabled():
        return {"ok": False, "error": "AI_AGENT_SERVICE_ENABLED is disabled"}
    body = {"contract_version": CONTRACT_VERSION, **payload}
    headers = {
        "Content-Type": "application/json",
        "X-AI-Agent-Token": _service_token(),
    }
    try:
        resp = requests.post(f"{_service_url()}{path}", json=body, headers=headers, timeout=timeout_s)
        if resp.status_code != 200:
            logger.warning("ai-agent-service %s returned HTTP %s", path, resp.status_code)
            return {"ok": False, "error": f"AI agent service HTTP {resp.status_code}"}
        data = resp.json()
        if not isinstance(data, dict):
            return {"ok": False, "error": "Invalid JSON object from ai-agent-service"}
        return data
    except Exception as exc:
        logger.warning("ai-agent-service %s unreachable: %s", path, type(exc).__name__)
        return {"ok": False, "error": str(exc)}


def analyze_business_task(
    *,
    task: str,
    case_status: str,
    erp_facts: Dict[str, Any],
    constraints: Dict[str, Any],
    document: Optional[str] = None,
) -> Dict[str, Any]:
    res = _post_v1(
        "/v1/business/analyze",
        {
            "task": task,
            "case_status": case_status,
            "document": document,
            "erp_facts": erp_facts,
            "constraints": constraints,
        },
        timeout_s=35.0,
    )
    if res.get("analysis_html"):
        res["analysis_html"] = sanitize_agent_html(res["analysis_html"])
    return res


def generate_case_digest(overview: Dict[str, Any]) -> Dict[str, Any]:
    return _post_v1("/v1/case/digest", {"overview": overview}, timeout_s=8.0)


def parse_case_onboarding(raw_text: str) -> Dict[str, Any]:
    return _post_v1("/v1/case/onboarding", {"raw_text": raw_text}, timeout_s=28.0)


def extract_document_ocr(text: str, doc_code: str = "") -> Dict[str, Any]:
    return _post_v1("/v1/document/ocr", {"text": text, "doc_code": doc_code}, timeout_s=28.0)


def synthesize_chat(
    *,
    branch: str,
    query: str,
    erp_facts: Optional[Dict[str, Any]] = None,
    deep_rag_result: Optional[Dict[str, Any]] = None,
    sliding_window: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    res = _post_v1(
        "/v1/chat/synthesize",
        {
            "branch": branch,
            "query": query,
            "erp_facts": erp_facts,
            "deep_rag_result": deep_rag_result,
            "sliding_window": sliding_window or [],
        },
        timeout_s=35.0,
    )
    if res.get("content_html"):
        res["content_html"] = sanitize_agent_html(res["content_html"])
    return res


def run_router_gate(
    *,
    message: str,
    case_id: Optional[str],
    working_state: Dict[str, Any],
    recent_turns: List[Dict[str, str]],
    forced_action: Optional[str],
) -> Dict[str, Any]:
    return _post_v1(
        "/v1/router/gate",
        {
            "message": message,
            "case_id": case_id,
            "working_state": working_state,
            "recent_turns": recent_turns,
            "forced_action": forced_action,
        },
        timeout_s=14.0,
    )


def rerank_hs_candidates(
    *,
    raw_query: str,
    candidates: List[Dict[str, Any]],
    legal_notes: List[Dict[str, Any]],
) -> Dict[str, Any]:
    return _post_v1(
        "/v1/hs/rerank",
        {
            "raw_query": raw_query,
            "candidates": candidates,
            "legal_notes": legal_notes,
        },
        timeout_s=18.0,
    )
