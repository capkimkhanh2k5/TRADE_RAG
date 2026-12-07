"""
ocr_and_crosscheck.py — M3: Document OCR Extraction & 3-Way Cross-Checking
==========================================================================
1. Extracts structured logistics entities (packages, gross/net weight, CBM,
   total_amount, currency, containers, seals, items) from Invoice, Packing List,
   and Bill of Lading via LLM structured JSON (reusing trade_case_ai helpers).
2. Performs deterministic Python 3-way cross-checking across PO vs Commercial
   Invoice (DOC-CI) vs Packing List (DOC-PL) vs Bill of Lading (DOC-BL) using
   configurable tolerances (never delegates numeric comparison to LLM).
"""

from __future__ import annotations

import json
import logging
from typing import Any, Callable, Dict, List, Optional

try:
    import frappe
    from frappe import _
except ImportError:
    frappe = None
    _ = lambda msg: msg

from logistics_wizard.trade_case_ai import (
    _default_llm_fn,
    _parse_json_object,
    extract_text_from_contract_bytes,
)

logger = logging.getLogger("logistics_wizard.document_engine.ocr_and_crosscheck")


def _safe_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        return float(str(val).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def _safe_int(val: Any) -> Optional[int]:
    f = _safe_float(val)
    return int(round(f)) if f is not None else None


def normalize_extracted_doc(raw: Dict[str, Any], doc_code: str = "") -> Dict[str, Any]:
    containers = raw.get("containers") or []
    if not isinstance(containers, list):
        containers = [str(containers)]
    seals = raw.get("seals") or []
    if not isinstance(seals, list):
        seals = [str(seals)]
    items = raw.get("item_descriptions") or raw.get("items") or []
    if not isinstance(items, list):
        items = [str(items)]

    return {
        "doc_code": str(raw.get("doc_code") or doc_code or "").strip().upper(),
        "doc_number": str(raw.get("doc_number") or "").strip(),
        "packages": _safe_int(raw.get("packages")),
        "gross_weight_kg": _safe_float(raw.get("gross_weight_kg")),
        "net_weight_kg": _safe_float(raw.get("net_weight_kg")),
        "volume_cbm": _safe_float(raw.get("volume_cbm")),
        "total_amount": _safe_float(raw.get("total_amount")),
        "currency": str(raw.get("currency") or "").strip().upper()[:10],
        "containers": sorted({str(c).strip().upper() for c in containers if str(c).strip()}),
        "seals": sorted({str(s).strip().upper() for s in seals if str(s).strip()}),
        "item_descriptions": [str(i).strip() for i in items if str(i).strip()],
    }


def extract_document_entities(
    text_or_bytes: Any,
    *,
    doc_code: str = "",
    filename: str = "",
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Extract structured shipping/commercial entities from document text or bytes."""
    if isinstance(text_or_bytes, (bytes, bytearray)):
        text = extract_text_from_contract_bytes(bytes(text_or_bytes), filename=filename)
    else:
        text = str(text_or_bytes or "").strip()

    if len(text) < 15:
        return {"ok": False, "error": "Nội dung chứng từ quá ngắn để bóc tách OCR.", "data": {}}

    DOC_CODE_LABELS = {
        "DOC-CI": "Commercial Invoice",
        "DOC-PL": "Packing List",
        "DOC-BL": "Bill of Lading (B/L)",
        "DOC-AWB": "Air Waybill (AWB)",
        "DOC-SC": "Sales Contract",
        "DOC-CO": "Certificate of Origin (C/O)",
        "DOC-DO": "Delivery Order (D/O)",
        "DOC-INS": "Cargo Insurance Policy",
        "DOC-CUS-IMP": "Import Customs Declaration",
        "DOC-CUS-EXP": "Export Customs Declaration",
    }
    expected_label = DOC_CODE_LABELS.get((doc_code or "").strip().upper(), doc_code or "Chứng từ XNK")

    caller = llm_fn or _default_llm_fn
    from logistics_wizard.copilot_engine.llm_client import ensure_ai_service_on_path
    ensure_ai_service_on_path()
    from ai_agent import record_ai_usage
    from ai_agent.document_agent import build_document_ocr_messages

    messages = build_document_ocr_messages(doc_code, expected_label, text)
    logger.info("[M3-OCR] Extracting entities for doc_code='%s' (chars=%d)", doc_code, len(text))
    resp = caller(messages, json_mode=True, fast=True)
    if not resp or not (resp.get("ok") or resp.get("success")):
        err = (resp or {}).get("error") or "LLM không khả dụng"
        logger.warning("[M3-OCR] LLM failed for %s: %s", doc_code, err)
        return {"ok": False, "error": err, "data": {}}
    record_ai_usage("document_ocr", resp.get("model", ""), resp.get("usage"))

    try:
        parsed = _parse_json_object(resp.get("content") or "")
        if parsed.get("is_trade_document") is False:
            reason = str(parsed.get("rejection_reason") or "Tài liệu không phải chứng từ Xuất Nhập Khẩu hợp lệ.").strip()
            logger.info("[M3-OCR] Rejected non-trade document for %s: %s", doc_code, reason)
            return {"ok": False, "error": reason, "data": {}}
        if parsed.get("matches_expected_doc_type") is False:
            detected = str(parsed.get("detected_doc_type") or "Loại chứng từ khác").strip()
            reason = str(
                parsed.get("rejection_reason")
                or f"Sai loại chứng từ: file đính kèm là '{detected}', không khớp với '{expected_label}' ({doc_code})."
            ).strip()
            logger.info("[M3-OCR] Rejected mismatched doc_type for %s (detected='%s')", doc_code, detected)
            return {"ok": False, "error": reason, "data": {}}
        normalized = normalize_extracted_doc(parsed, doc_code=doc_code)
        has_ocr_signal = any([
            normalized["doc_number"],
            normalized["packages"] is not None,
            normalized["gross_weight_kg"] is not None,
            normalized["net_weight_kg"] is not None,
            normalized["volume_cbm"] is not None,
            normalized["total_amount"] is not None,
            bool(normalized["containers"]),
            bool(normalized["item_descriptions"]),
        ])
        if not has_ocr_signal:
            reason = str(parsed.get("rejection_reason") or "Không tìm thấy số liệu chứng từ XNK trong tài liệu.").strip()
            logger.info("[M3-OCR] Rejected document with zero OCR signals for %s", doc_code)
            return {"ok": False, "error": reason, "data": {}}
        logger.info("[M3-OCR] Extracted ok doc_code=%s pkg=%s gw=%s", doc_code, normalized["packages"], normalized["gross_weight_kg"])
        return {"ok": True, "data": normalized, "model": resp.get("model", "")}
    except Exception as exc:
        logger.warning("[M3-OCR] Failed to parse JSON for %s: %s", doc_code, exc)
        return {"ok": False, "error": f"JSON OCR không hợp lệ: {exc}", "data": {}}


def _pct_diff(a: float, b: float) -> float:
    denom = max(abs(a), abs(b), 1e-9)
    return abs(a - b) / denom * 100.0


def run_three_way_cross_check(
    po_data: Optional[Dict[str, Any]],
    docs_by_code: Dict[str, Dict[str, Any]],
    *,
    weight_tol_pct: float = 0.5,
    volume_tol_pct: float = 1.0,
    amount_tol: float = 0.01,
) -> Dict[str, Any]:
    """
    Deterministic cross-check across PO, DOC-CI (Invoice), DOC-PL (Packing List), DOC-BL (B/L).
    """
    checks: List[Dict[str, Any]] = []
    mismatches: List[str] = []

    ci = docs_by_code.get("DOC-CI") or {}
    pl = docs_by_code.get("DOC-PL") or {}
    bl = docs_by_code.get("DOC-BL") or {}
    po = po_data or {}

    # 1. Packages (PL vs BL vs CI)
    pkg_vals = {k: d.get("packages") for k, d in (("CI", ci), ("PL", pl), ("BL", bl)) if d.get("packages") is not None}
    if len(pkg_vals) >= 2:
        unique_pkgs = set(pkg_vals.values())
        ok = len(unique_pkgs) == 1
        detail = ", ".join(f"{k}={v}" for k, v in pkg_vals.items())
        checks.append({"field": "packages", "sources": pkg_vals, "status": "Match" if ok else "Mismatch", "detail": detail})
        if not ok:
            mismatches.append(f"Lệch số kiện ({detail})")

    # 2. Gross Weight (PL vs BL vs CI)
    gw_vals = {k: d.get("gross_weight_kg") for k, d in (("CI", ci), ("PL", pl), ("BL", bl)) if d.get("gross_weight_kg") is not None}
    if len(gw_vals) >= 2:
        vals = list(gw_vals.values())
        diff_pct = _pct_diff(min(vals), max(vals))
        ok = diff_pct <= weight_tol_pct
        detail = ", ".join(f"{k}={v}kg" for k, v in gw_vals.items()) + f" (lệch {diff_pct:.2f}%)"
        checks.append({"field": "gross_weight_kg", "sources": gw_vals, "status": "Match" if ok else "Mismatch", "detail": detail})
        if not ok:
            mismatches.append(f"Lệch Gross Weight ({detail})")

    # 3. Net Weight (CI vs PL)
    nw_vals = {k: d.get("net_weight_kg") for k, d in (("CI", ci), ("PL", pl)) if d.get("net_weight_kg") is not None}
    if len(nw_vals) >= 2:
        vals = list(nw_vals.values())
        diff_pct = _pct_diff(min(vals), max(vals))
        ok = diff_pct <= weight_tol_pct
        detail = ", ".join(f"{k}={v}kg" for k, v in nw_vals.items()) + f" (lệch {diff_pct:.2f}%)"
        checks.append({"field": "net_weight_kg", "sources": nw_vals, "status": "Match" if ok else "Mismatch", "detail": detail})
        if not ok:
            mismatches.append(f"Lệch Net Weight ({detail})")

    # 4. Volume CBM (PL vs BL)
    cbm_vals = {k: d.get("volume_cbm") for k, d in (("PL", pl), ("BL", bl)) if d.get("volume_cbm") is not None}
    if len(cbm_vals) >= 2:
        vals = list(cbm_vals.values())
        diff_pct = _pct_diff(min(vals), max(vals))
        ok = diff_pct <= volume_tol_pct
        detail = ", ".join(f"{k}={v} CBM" for k, v in cbm_vals.items()) + f" (lệch {diff_pct:.2f}%)"
        checks.append({"field": "volume_cbm", "sources": cbm_vals, "status": "Match" if ok else "Mismatch", "detail": detail})
        if not ok:
            mismatches.append(f"Lệch thể tích CBM ({detail})")

    # 5. Total Amount & Currency (PO vs CI)
    po_amt = _safe_float(po.get("order_amount") or po.get("grand_total"))
    ci_amt = _safe_float(ci.get("total_amount"))
    if po_amt is not None and ci_amt is not None:
        diff_amt = abs(po_amt - ci_amt)
        po_cur = str(po.get("currency") or "").upper()
        ci_cur = str(ci.get("currency") or "").upper()
        cur_ok = (not po_cur or not ci_cur or po_cur == ci_cur)
        ok = (diff_amt <= amount_tol) and cur_ok
        detail = f"PO={po_amt} {po_cur}, CI={ci_amt} {ci_cur}"
        checks.append({"field": "total_amount", "sources": {"PO": po_amt, "CI": ci_amt}, "status": "Match" if ok else "Mismatch", "detail": detail})
        if not ok:
            mismatches.append(f"Lệch tổng tiền/tiền tệ ({detail})")

    # 6. Container numbers (PL vs BL)
    pl_conts = set(pl.get("containers") or [])
    bl_conts = set(bl.get("containers") or [])
    if pl_conts and bl_conts:
        ok = pl_conts == bl_conts
        detail = f"PL={sorted(pl_conts)}, BL={sorted(bl_conts)}"
        checks.append({"field": "containers", "sources": {"PL": sorted(pl_conts), "BL": sorted(bl_conts)}, "status": "Match" if ok else "Mismatch", "detail": detail})
        if not ok:
            mismatches.append(f"Lệch số container ({detail})")

    if not checks:
        status = "Insufficient Data"
        summary = "Chưa đủ dữ liệu OCR từ ít nhất 2 chứng từ (CI/PL/BL/PO) để đối chiếu chéo."
    elif mismatches:
        status = "Mismatch"
        summary = f"Phát hiện {len(mismatches)} sai lệch: " + "; ".join(mismatches)
    else:
        status = "Matched"
        summary = f"Khớp 100% qua {len(checks)} tiêu chí đối chiếu (PO / Invoice / PL / B/L)."

    logger.info("[M3-CrossCheck] status=%s checks=%d mismatches=%d", status, len(checks), len(mismatches))
    return {
        "status": status,
        "checks": checks,
        "mismatches": mismatches,
        "summary": summary,
    }


def _whitelist_decorator():
    if frappe and hasattr(frappe, "whitelist"):
        return frappe.whitelist()
    return lambda fn: fn


@_whitelist_decorator()
def extract_trade_document_ocr(doc_name: str, raw_text: Optional[str] = None) -> Dict[str, Any]:
    """Extract OCR entities from a Trade Document's attached file (or raw_text) and persist to DB."""
    if not doc_name:
        frappe.throw(_("Thiếu doc_name."))
    if frappe and hasattr(frappe, "has_permission") and not frappe.has_permission("Trade Document", "write", doc_name):
        frappe.throw(_("Bạn không có quyền chỉnh sửa Trade Document {0}.").format(doc_name), frappe.PermissionError)

    doc = frappe.get_doc("Trade Document", doc_name)
    text_or_bytes: Any = (raw_text or "").strip()
    filename = ""
    if not text_or_bytes:
        file_url = getattr(doc, "file_url", None)
        if not file_url:
            return {"ok": False, "error": "Chứng từ chưa có file đính kèm (file_url) hoặc nội dung text."}
        file_id = frappe.db.get_value("File", {"file_url": file_url}, "name")
        if not file_id:
            return {"ok": False, "error": f"Không tìm thấy File '{file_url}' trong hệ thống."}
        file_doc = frappe.get_doc("File", file_id)
        content = file_doc.get_content()
        text_or_bytes = content.encode("utf-8") if isinstance(content, str) else content
        filename = getattr(file_doc, "file_name", "") or file_url

    res = extract_document_entities(text_or_bytes, doc_code=getattr(doc, "document_code", ""), filename=filename)
    if res.get("ok"):
        doc.ocr_status = "Extracted"
        doc.ocr_extracted_json = json.dumps(res["data"], ensure_ascii=False, indent=2)
    else:
        doc.ocr_status = "Failed"
    doc.save()
    return res


@_whitelist_decorator()
def cross_check_trade_case_documents(case_id: str) -> Dict[str, Any]:
    """Run 3-Way Cross-Check across PO/Trade Case + Trade Documents (CI/PL/BL) for a Trade Case."""
    if not case_id:
        frappe.throw(_("Thiếu case_id."))
    if frappe and hasattr(frappe, "has_permission") and not frappe.has_permission("Trade Case", "read", case_id):
        frappe.throw(_("Bạn không có quyền xem Trade Case {0}.").format(case_id), frappe.PermissionError)

    tc_doc = frappe.get_doc("Trade Case", case_id)
    po_data = {
        "order_amount": getattr(tc_doc, "order_amount", None),
        "currency": getattr(tc_doc, "currency", None),
    }

    doc_rows = frappe.get_all(
        "Trade Document",
        filters={"trade_case": case_id},
        fields=["name", "document_code", "ocr_extracted_json"],
    )
    docs_by_code: Dict[str, Dict[str, Any]] = {}
    for row in doc_rows:
        code = str(row.get("document_code") or "").upper()
        raw_json = row.get("ocr_extracted_json")
        if code and raw_json:
            try:
                docs_by_code[code] = json.loads(raw_json)
            except Exception as exc:
                logger.warning("[M3-CrossCheck] Invalid JSON on Trade Document %s: %s", row.get("name"), exc)

    result = run_three_way_cross_check(po_data, docs_by_code)

    for row in doc_rows:
        code = str(row.get("document_code") or "").upper()
        if code in ("DOC-CI", "DOC-PL", "DOC-BL"):
            frappe.db.set_value(
                "Trade Document",
                row["name"],
                {
                    "cross_check_status": result["status"],
                    "cross_check_summary": result["summary"],
                },
                update_modified=False,
            )
        else:
            frappe.db.set_value(
                "Trade Document",
                row["name"],
                {
                    "cross_check_status": "N/A",
                    "cross_check_summary": "Không áp dụng đối chiếu 3 bên (chỉ áp dụng cho CI / PL / B/L).",
                },
                update_modified=False,
            )

    return {"case_id": case_id, **result}
