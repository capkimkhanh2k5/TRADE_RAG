"""
trade_case_ai.py — M1 AI Helpers: Smart Case Onboarding & Executive Case Digest
================================================================================
Reuses copilot_engine.llm_client for LLM calls with strict JSON validation,
Redis caching (by live payload hash), and deterministic rule-based fallback
for Executive Case Digest when LLM is offline.
"""

from __future__ import annotations

import hashlib
import io
import json
import logging
import re
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

try:
    import frappe
    from frappe import _
except ImportError:
    frappe = None
    _ = lambda msg: msg

logger = logging.getLogger("logistics_wizard.trade_case_ai")

VALID_TRADE_TYPES = {"Import", "Export"}
VALID_MODES = {"Ocean", "Air", "Land"}
VALID_INCOTERMS = {"EXW", "FCA", "FAS", "FOB", "CFR", "CIF", "CPT", "CIP", "DAP", "DPU", "DDP"}


def _default_llm_fn(messages: List[Dict[str, str]], *, json_mode: bool = False, fast: bool = True) -> Dict[str, Any]:
    from logistics_wizard.copilot_engine.llm_client import chat_completion
    return chat_completion(messages, temperature=0.1, max_tokens=900, timeout=25, json_mode=json_mode, fast=fast)


MAX_CONTRACT_BYTES = 5 * 1024 * 1024


def extract_text_from_contract_bytes(content: bytes, filename: str = "") -> str:
    """Extract plain text from uploaded .txt/.md/.csv or .pdf contract bytes."""
    if not content:
        raise ValueError("File nội dung rỗng, không thể trích xuất.")
    if len(content) > MAX_CONTRACT_BYTES:
        raise ValueError("File vượt quá giới hạn 5 MB.")
    ext = (filename.rsplit(".", 1)[-1].lower() if "." in filename else "").strip()
    logger.info("[M1-Onboarding] Extracting text from file='%s' (ext='%s', bytes=%d)", filename, ext, len(content))

    if ext in ("txt", "md", "csv", "json", ""):
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            text = content.decode("latin-1", errors="replace")
        if text.strip():
            return text.strip()

    if ext == "pdf" or content[:4] == b"%PDF":
        for pkg_name in ("pypdf", "PyPDF2"):
            try:
                mod = __import__(pkg_name)
                reader = mod.PdfReader(io.BytesIO(content))
                pages = [(page.extract_text() or "").strip() for page in reader.pages]
                joined = "\n".join(p for p in pages if p).strip()
                if joined:
                    return joined
            except ImportError:
                continue
            except Exception as exc:
                logger.warning("[M1-Onboarding] %s failed on '%s': %s", pkg_name, filename, exc)

        try:
            import pdfplumber  # type: ignore
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                pages = [(p.extract_text() or "").strip() for p in pdf.pages]
                joined = "\n".join(p for p in pages if p).strip()
                if joined:
                    return joined
        except ImportError:
            pass
        except Exception as exc:
            logger.warning("[M1-Onboarding] pdfplumber failed on '%s': %s", filename, exc)

        raise ValueError("Không đọc được text từ file PDF (có thể PDF dạng ảnh scan hoặc thiếu thư viện pypdf).")

    raise ValueError(f"Định dạng file '{ext or 'unknown'}' chưa hỗ trợ bóc tách trực tiếp; hãy dùng PDF text hoặc TXT.")


def _parse_json_object(raw: str) -> Dict[str, Any]:
    cleaned = (raw or "").strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL).strip()
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if match:
        cleaned = match.group(0)
    data = json.loads(cleaned)
    if not isinstance(data, dict):
        raise ValueError("LLM output is not a JSON object")
    return data


def _normalize_onboarding_payload(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    warnings: List[str] = list(raw_data.get("warnings") or [])

    trade_type = str(raw_data.get("trade_type") or "Import").strip().title()
    if trade_type not in VALID_TRADE_TYPES:
        warnings.append(f"trade_type '{trade_type}' không hợp lệ, mặc định về 'Import'.")
        trade_type = "Import"

    mode = str(raw_data.get("shipping_mode") or "Ocean").strip().title()
    if mode not in VALID_MODES:
        warnings.append(f"shipping_mode '{mode}' không hợp lệ, mặc định về 'Ocean'.")
        mode = "Ocean"

    incoterm = str(raw_data.get("incoterm") or "").strip().upper()
    if incoterm and incoterm not in VALID_INCOTERMS:
        warnings.append(f"incoterm '{incoterm}' không nằm trong Incoterms 2020.")

    currency = str(raw_data.get("currency") or "USD").strip().upper()[:10]
    try:
        order_amount = float(raw_data.get("order_amount") or 0.0)
        if order_amount < 0:
            order_amount = 0.0
            warnings.append("order_amount âm đã được đặt lại về 0.")
    except (TypeError, ValueError):
        order_amount = 0.0
        warnings.append("Không parse được order_amount sang số.")

    try:
        confidence = float(raw_data.get("confidence") or 0.8)
        confidence = max(0.0, min(1.0, confidence))
    except (TypeError, ValueError):
        confidence = 0.7

    expected_items = raw_data.get("expected_items")
    if not isinstance(expected_items, list):
        expected_items = []

    return {
        "trade_type": trade_type,
        "partner_name": str(raw_data.get("partner_name") or "").strip(),
        "incoterm": incoterm,
        "shipping_mode": mode,
        "origin_port": str(raw_data.get("origin_port") or "").strip(),
        "destination_port": str(raw_data.get("destination_port") or "").strip(),
        "origin_country": str(raw_data.get("origin_country") or "").strip(),
        "destination_country": str(raw_data.get("destination_country") or "").strip(),
        "currency": currency,
        "order_amount": round(order_amount, 2),
        "payment_terms": str(raw_data.get("payment_terms") or "").strip(),
        "contract_no": str(raw_data.get("contract_no") or "").strip(),
        "expected_items": expected_items,
        "confidence": round(confidence, 2),
        "warnings": warnings,
    }


def parse_contract_to_trade_case_fields(
    contract_text: str,
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Extract structured Trade Case fields from contract/PO text via LLM."""
    text = (contract_text or "").strip()
    if len(text) < 20:
        return {"ok": False, "error": "Nội dung hợp đồng quá ngắn (< 20 ký tự) để bóc tách.", "fields": {}, "source": "validation"}

    caller = llm_fn or _default_llm_fn
    system_prompt = (
        "Bạn là chuyên gia chứng từ Xuất Nhập Khẩu. Trước tiên kiểm tra xem văn bản có phải là "
        "Hợp đồng ngoại thương, Purchase Order (PO), Proforma/Commercial Invoice, Packing List hay B/L không. "
        "Trả về DUY NHẤT một JSON object với các key: "
        "is_trade_document (boolean: false nếu là bảng điểm, CV, báo chí hoặc tài liệu không liên quan XNK), "
        "rejection_reason (chuỗi giải thích ngắn bằng tiếng Việt nếu is_trade_document=false), "
        "trade_type ('Import' hoặc 'Export'), partner_name, contract_no, incoterm (vd CIF/FOB/DDP), "
        "shipping_mode ('Ocean'/'Air'/'Land'), origin_port, destination_port, origin_country, "
        "destination_country, currency (vd USD/EUR/VND), order_amount (số), payment_terms, "
        "expected_items (mảng {item_name, qty, uom, amount}), confidence (0..1), warnings (mảng chuỗi). "
        "Không bịa số liệu nếu văn bản không nêu; nếu is_trade_document=false thì để trống các trường XNK."
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": text[:8000]},
    ]
    logger.info("[M1-Onboarding] Calling LLM to extract Trade Case fields (chars=%d)", len(text))
    resp = caller(messages, json_mode=True, fast=True)
    if not resp or not (resp.get("ok") or resp.get("success")):
        err = (resp or {}).get("error") or "LLM không khả dụng"
        logger.warning("[M1-Onboarding] LLM extraction failed: %s", err)
        return {"ok": False, "error": err, "fields": {}, "source": "llm_error"}

    try:
        parsed = _parse_json_object(resp.get("content") or "")
        if parsed.get("is_trade_document") is False:
            reason = str(parsed.get("rejection_reason") or "Tài liệu không phải hợp đồng/PO hoặc chứng từ Xuất Nhập Khẩu.").strip()
            logger.info("[M1-Onboarding] Rejected non-trade document: %s", reason)
            return {"ok": False, "error": reason, "fields": {}, "source": "validation"}
        normalized = _normalize_onboarding_payload(parsed)
        has_core_signal = any([
            normalized["partner_name"],
            normalized["incoterm"],
            normalized["contract_no"],
            normalized["order_amount"] > 0,
            normalized["origin_port"],
            normalized["destination_port"],
        ])
        if not has_core_signal:
            reason = str(parsed.get("rejection_reason") or "Không tìm thấy thông tin hợp đồng/PO hoặc lô hàng XNK trong tài liệu.").strip()
            logger.info("[M1-Onboarding] Rejected document with zero trade signals")
            return {"ok": False, "error": reason, "fields": {}, "source": "validation"}
        logger.info("[M1-Onboarding] Extracted fields ok (partner='%s', incoterm='%s')", normalized["partner_name"], normalized["incoterm"])
        return {
            "ok": True,
            "fields": normalized,
            "model": resp.get("model", ""),
            "source": "llm",
        }
    except Exception as exc:
        logger.warning("[M1-Onboarding] Failed to parse LLM JSON: %s", exc)
        return {"ok": False, "error": f"LLM trả về JSON không hợp lệ: {exc}", "fields": {}, "source": "parse_error"}


def _build_digest_signature(overview: Dict[str, Any]) -> Dict[str, Any]:
    header = overview.get("header") or {}
    lifecycle = overview.get("lifecycle") or {}
    ship = overview.get("shipment_summary") or {}
    docs = overview.get("document_readiness") or {}
    customs = overview.get("customs_readiness") or {}
    cost = overview.get("cost_summary") or {}
    exceptions = overview.get("open_exceptions") or []

    missing_names = [m.get("name") or m.get("code") for m in (docs.get("missing_urgent") or []) if m.get("name") or m.get("code")]
    return {
        "case_id": header.get("case_id") or overview.get("case_id") or "",
        "trade_type": header.get("trade_type") or "Import",
        "health": header.get("health") or "Healthy",
        "current_stage": lifecycle.get("current_stage") or "PO",
        "delay_days": ship.get("delay_days") or 0,
        "shipment_status": ship.get("status") or "",
        "doc_pct": docs.get("percentage") or 0,
        "missing_urgent": missing_names[:3],
        "customs_status": customs.get("status") or "",
        "clearance_status": customs.get("clearance_status") or "",
        "cost_variance_pct": cost.get("variance_pct") or 0,
        "open_exceptions_count": len(exceptions),
    }


def _format_rule_fallback_digest(sig: Dict[str, Any]) -> str:
    parts = [
        f"Lô hàng {sig['case_id']} ({sig['trade_type']}) đang ở giai đoạn {sig['current_stage']}, sức khỏe {sig['health']}."
    ]
    if float(sig.get("delay_days") or 0) > 0:
        parts.append(f"Vận chuyển đang trễ {sig['delay_days']} ngày ({sig['shipment_status'] or 'In Transit'}).")
    else:
        parts.append(f"Vận chuyển {sig['shipment_status'] or 'đúng tiến độ'}.")

    if sig.get("missing_urgent"):
        parts.append(f"Chứng từ đạt {sig['doc_pct']}%, đang thiếu khẩn: {', '.join(sig['missing_urgent'])}.")
    else:
        parts.append(f"Hồ sơ chứng từ đạt {sig['doc_pct']}%.")

    parts.append(
        f"Hải quan: {sig['clearance_status'] or sig['customs_status'] or 'Đang xử lý'}; "
        f"chênh lệch chi phí {sig['cost_variance_pct']}%; có {sig['open_exceptions_count']} sự cố đang mở."
    )
    return " ".join(parts)


def generate_executive_case_digest(
    overview: Dict[str, Any],
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
    cache: Optional[Any] = None,
) -> Dict[str, Any]:
    """Generate a concise 2-4 sentence Vietnamese executive digest with Redis hash cache & deterministic fallback."""
    sig = _build_digest_signature(overview)
    case_id = sig["case_id"] or "UNKNOWN"
    sig_json = json.dumps(sig, sort_keys=True, ensure_ascii=False)
    payload_hash = hashlib.sha256(sig_json.encode("utf-8")).hexdigest()[:16]
    cache_key = f"tc_digest:{case_id}:{payload_hash}"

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

    caller = llm_fn or _default_llm_fn
    messages = [
        {
            "role": "system",
            "content": (
                "Bạn là trợ lý điều hành chuỗi cung ứng XNK. Dựa vào JSON trạng thái lô hàng, "
                "hãy viết đúng 2-3 câu tiếng Việt súc tích, rõ ràng cho Giám đốc: nêu giai đoạn hiện tại, "
                "tình trạng tàu/chứng từ/hải quan, chênh lệch chi phí và sự cố cần chú ý (nếu có). Không bịa số."
            ),
        },
        {"role": "user", "content": sig_json},
    ]

    summary_text = ""
    source = "rule_fallback"
    try:
        resp = caller(messages, json_mode=False, fast=True)
        if resp and (resp.get("ok") or resp.get("success")) and str(resp.get("content") or "").strip():
            summary_text = str(resp["content"]).strip()
            source = "llm"
            logger.info("[M1-Digest] Generated via LLM for %s (%s)", case_id, payload_hash)
    except Exception as exc:
        logger.warning("[M1-Digest] LLM unavailable for %s, using rule fallback: %s", case_id, exc)

    if not summary_text:
        summary_text = _format_rule_fallback_digest(sig)
        source = "rule_fallback"
        logger.info("[M1-Digest] Generated via rule_fallback for %s (%s)", case_id, payload_hash)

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
        file_name = frappe.db.get_value("File", {"file_url": file_url}, "name") if (frappe and getattr(frappe, "db", None)) else None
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
