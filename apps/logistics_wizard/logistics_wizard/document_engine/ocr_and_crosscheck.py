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

from logistics_wizard.copilot_engine.agent_client import (
    extract_contract_bytes,
    extract_document_ocr,
    run_ocr_with_llm_fn,
)

logger = logging.getLogger("logistics_wizard.document_engine.ocr_and_crosscheck")


def _safe_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        return float(str(val).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def extract_document_entities(
    text_or_bytes: Any,
    *,
    doc_code: str = "",
    filename: str = "",
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Extract structured shipping/commercial entities via ai-agent-service (deterministic cross-check stays local)."""
    if isinstance(text_or_bytes, (bytes, bytearray)):
        text = extract_contract_bytes(bytes(text_or_bytes), filename=filename)
    else:
        text = str(text_or_bytes or "").strip()

    if len(text) < 15:
        return {"ok": False, "error": "Nội dung chứng từ quá ngắn để bóc tách OCR.", "data": {}}

    if llm_fn is not None:
        return run_ocr_with_llm_fn(text, doc_code, llm_fn)

    resp = extract_document_ocr(text, doc_code=doc_code)
    if not resp or not resp.get("ok"):
        return {
            "ok": False,
            "rejected": bool((resp or {}).get("rejected")),
            "error": (resp or {}).get("error") or "AI service không khả dụng",
            "data": {},
        }
    return {
        "ok": True,
        "rejected": False,
        "data": resp.get("data") or {},
        "model": (resp.get("meta") or {}).get("model", ""),
    }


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
        doc.ocr_extracted_json = json.dumps(
            {
                "rejected": bool(res.get("rejected", True)),
                "reason": res.get("error") or "Trích xuất OCR thất bại.",
            },
            ensure_ascii=False,
            indent=2,
        )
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
        fields=["name", "document_code", "ocr_status", "ocr_extracted_json"],
    )
    docs_by_code: Dict[str, Dict[str, Any]] = {}
    for row in doc_rows:
        code = str(row.get("document_code") or "").upper()
        if row.get("ocr_status") != "Extracted":
            continue
        raw_json = row.get("ocr_extracted_json")
        if code and raw_json:
            try:
                parsed = json.loads(raw_json)
                if isinstance(parsed, dict) and not parsed.get("rejected"):
                    docs_by_code[code] = parsed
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
