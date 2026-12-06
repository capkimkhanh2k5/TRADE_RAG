"""
trade_case_ai.py — M1 AI Adapter: Smart Case Onboarding & Executive Case Digest v5
==================================================================================
Thin ERPNext adapter delegating LLM inference to ai-agent-service (:8003).
Preserves Redis caching, deterministic rule fallback, and unit-test llm_fn hooks.
"""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Optional

try:
    import frappe
    from frappe import _
except ImportError:
    frappe = None
    _ = lambda msg: msg

from logistics_wizard.copilot_engine.agent_client import (
    extract_contract_bytes,
    generate_case_digest,
    get_digest_helpers,
    parse_case_onboarding,
    run_onboarding_with_llm_fn,
)

logger = logging.getLogger("logistics_wizard.trade_case_ai")


def extract_text_from_contract_bytes(content: bytes, filename: str = "") -> str:
    """Extract plain text from uploaded .txt/.md/.csv or .pdf contract bytes."""
    return extract_contract_bytes(content, filename)


def parse_contract_to_trade_case_fields(
    contract_text: str,
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Extract structured Trade Case fields from contract/PO text via ai-agent-service."""
    text = (contract_text or "").strip()
    if len(text) < 20:
        return {
            "ok": False,
            "error": "Nội dung hợp đồng quá ngắn (< 20 ký tự) để bóc tách.",
            "fields": {},
            "source": "validation",
        }

    if llm_fn is not None:
        return run_onboarding_with_llm_fn(text, llm_fn)

    resp = parse_case_onboarding(text)
    if not resp or not resp.get("ok"):
        source = resp.get("source") or "llm_error"
        return {
            "ok": False,
            "error": (resp or {}).get("error") or "AI service không khả dụng",
            "fields": {},
            "source": source,
        }
    return {
        "ok": True,
        "fields": resp.get("fields") or {},
        "model": (resp.get("meta") or {}).get("model", ""),
        "source": resp.get("source") or "llm",
    }


def _build_digest_signature(overview: Dict[str, Any]) -> Dict[str, Any]:
    build_sig, _, _ = get_digest_helpers()
    return build_sig(overview)


def _format_rule_fallback_digest(sig: Dict[str, Any]) -> str:
    _, format_rule, _ = get_digest_helpers()
    return format_rule(sig)


def generate_executive_case_digest(
    overview: Dict[str, Any],
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
    cache: Optional[Any] = None,
) -> Dict[str, Any]:
    """Cache-first Executive Case Digest v5 with 8s service call and deterministic fallback."""
    build_sig, format_rule, generate_local = get_digest_helpers()
    sig = build_sig(overview)
    case_id = sig["case_id"] or "UNKNOWN"
    sig_json = json.dumps(sig, sort_keys=True, ensure_ascii=False)
    payload_hash = hashlib.sha256(sig_json.encode("utf-8")).hexdigest()[:16]
    cache_key = f"tc_digest:{case_id}:{payload_hash}"

    if sig.get("status") in ("Closed", "Completed") or sig.get("current_stage") == "Closed":
        return {
            "summary": format_rule(sig),
            "source": "completed_case",
            "payload_hash": payload_hash,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    if cache is not None:
        cached = cache.get(cache_key) if isinstance(cache, dict) else cache.get_value(cache_key)
        if cached:
            logger.info("[M1-Digest] Cache hit for %s (%s)", case_id, payload_hash)
            return {
                "summary": cached,
                "source": "cache",
                "payload_hash": payload_hash,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }

    if llm_fn is not None:
        result = generate_local(overview, llm_fn=llm_fn)
        summary_text = result.get("summary") or format_rule(sig)
        source = result.get("source") or "rule_fallback"
    else:
        resp = generate_case_digest(overview)
        if resp and resp.get("ok") and str(resp.get("summary") or "").strip():
            summary_text = str(resp["summary"]).strip()
            source = str(resp.get("source") or "llm")
        else:
            summary_text = format_rule(sig)
            source = "rule_fallback"

    if cache is not None:
        if isinstance(cache, dict):
            cache[cache_key] = summary_text
        else:
            cache.set_value(cache_key, summary_text, expires_in_sec=1800)

    return {
        "summary": summary_text,
        "source": source,
        "payload_hash": payload_hash,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def _whitelist_decorator():
    if frappe and hasattr(frappe, "whitelist"):
        return frappe.whitelist()
    return lambda fn: fn


@_whitelist_decorator()
def parse_contract_for_trade_case(file_url: Optional[str] = None, raw_text: Optional[str] = None) -> Dict[str, Any]:
    """M1 Smart Case Onboarding: extract Trade Case fields from an uploaded contract/PO file or raw text."""
    if frappe and hasattr(frappe, "has_permission") and not frappe.has_permission("Trade Case", "create"):
        frappe.throw(_("Bạn không có quyền tạo Trade Case."), frappe.PermissionError)

    text_to_parse = (raw_text or "").strip()
    if file_url and not text_to_parse:
        file_name = (
            frappe.db.get_value("File", {"file_url": file_url}, "name")
            if (frappe and getattr(frappe, "db", None))
            else None
        )
        if not file_name:
            return {"ok": False, "error": f"Không tìm thấy file '{file_url}' trong hệ thống.", "fields": {}}
        file_doc = frappe.get_doc("File", file_name)
        content = file_doc.get_content()
        if isinstance(content, str):
            content = content.encode("utf-8")
        try:
            text_to_parse = extract_text_from_contract_bytes(content, getattr(file_doc, "file_name", "") or file_url)
        except Exception as exc:
            logger.warning("[M1-Onboarding] File extract error (%s): %s", file_url, exc)
            return {"ok": False, "error": str(exc), "fields": {}}

    return parse_contract_to_trade_case_fields(text_to_parse)


@_whitelist_decorator()
def get_trade_case_digest(case_id: str) -> Dict[str, Any]:
    """M1 Executive Case Digest endpoint for an existing Trade Case."""
    if not case_id:
        frappe.throw(_("Thiếu case_id."))
    if frappe and hasattr(frappe, "has_permission") and not frappe.has_permission("Trade Case", "read", case_id):
        frappe.throw(_("Bạn không có quyền xem Trade Case {0}.").format(case_id), frappe.PermissionError)
    from logistics_wizard.api import get_trade_case_overview_data

    overview = get_trade_case_overview_data(case_id=case_id)
    return overview.get("executive_digest") or {"summary": "", "source": "empty"}
