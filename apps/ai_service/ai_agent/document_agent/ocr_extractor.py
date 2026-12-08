"""M3 Document OCR Entity Extraction (Commercial Invoice, Packing List, Bill of Lading)."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE, UNTRUSTED_DATA_RULE

DOC_CODE_LABELS: Dict[str, str] = {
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

OCR_SYSTEM_PROMPT = (
    "Bạn là chuyên gia bóc tách thực thể chứng từ Xuất Nhập Khẩu (Commercial Invoice, Packing List, Bill of Lading / Air Waybill, Hợp đồng, C/O).\n"
    f"{UNTRUSTED_DATA_RULE}\n"
    f"{NO_TECHNICAL_LEAKAGE_RULE}\n"
    "Trước tiên PHẢI kiểm tra 2 điều kiện hợp lệ đối với văn bản trong `<document_text>`:\n"
    "- Điều kiện 1 (`is_trade_document`): văn bản có phải chứng từ XNK/vận tải hợp lệ không (false nếu là bảng điểm, CV, báo chí, tài liệu rác hoặc không liên quan XNK).\n"
    "- Điều kiện 2 (`matches_expected_doc_type`): loại chứng từ thực tế trong văn bản (`detected_doc_type`) có khớp với Expected Document Code được chỉ định không "
    "(ví dụ yêu cầu Bill of Lading `DOC-BL` mà file lại là Commercial Invoice hoặc Packing List thì đặt `matches_expected_doc_type=false` và ghi rõ `detected_doc_type`, ví dụ `'Commercial Invoice'`).\n"
    "Quy tắc trích xuất & chuẩn hóa dữ liệu:\n"
    "1. Đơn vị trọng lượng: chuẩn hóa `gross_weight_kg` và `net_weight_kg` về đơn vị **kg** "
    "(nếu chứng từ ghi `MT`/`TON`/`Tấn` thì nhân 1000; nếu ghi `LBS`/`Pound` thì nhân 0.453592). Giữ `volume_cbm` theo đơn vị m³ (CBM).\n"
    "2. Container & Seal: số container theo chuẩn **ISO 6346** gồm 4 chữ cái + 7 chữ số (ví dụ `MSKU1234567`); KHÔNG nhầm số Booking hoặc số Vận đơn thành số container.\n"
    "3. Theo loại chứng từ (`doc_code`): Vận đơn (B/L, AWB) thường không có giá trị thương mại `total_amount` -> để `null`; Commercial Invoice (CI) thường không có `seals` -> để mảng rỗng `[]`. TUYỆT ĐỐI không bịa hoặc suy diễn số liệu không có trong văn bản.\n"
    "4. Trả về DUY NHẤT một JSON object hợp lệ với các key: "
    "is_trade_document (boolean), matches_expected_doc_type (boolean), detected_doc_type (chuỗi tên loại chứng từ thực tế, vd 'Commercial Invoice'), "
    "rejection_reason (chuỗi ngắn bằng tiếng Việt nếu is_trade_document=false hoặc matches_expected_doc_type=false), "
    "doc_number, packages (số nguyên tổng số kiện), gross_weight_kg (số kg), net_weight_kg (số kg), "
    "volume_cbm (số m3), total_amount (số), currency (mã ISO 3 ký tự vd USD/EUR/VND), containers (mảng số cont), "
    "seals (mảng số seal), item_descriptions (mảng tên/mô tả hàng). Để `null` nếu không có."
)


class DocumentOcrOutput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    is_trade_document: bool = True
    matches_expected_doc_type: bool = True
    detected_doc_type: str = ""
    rejection_reason: str = ""
    doc_number: Optional[str] = None
    packages: Optional[int] = None
    gross_weight_kg: Optional[float] = None
    net_weight_kg: Optional[float] = None
    volume_cbm: Optional[float] = None
    total_amount: Optional[float] = None
    currency: Optional[str] = None
    containers: List[str] = Field(default_factory=list)
    seals: List[str] = Field(default_factory=list)
    item_descriptions: List[str] = Field(default_factory=list)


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


def extract_entities(
    text: str,
    *,
    doc_code: str = "",
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Extract structured shipping/commercial entities from plain document text."""
    cleaned = (text or "").strip()
    if len(cleaned) < 15:
        return {"ok": False, "rejected": True, "error": "Nội dung chứng từ quá ngắn để bóc tách OCR.", "data": {}}

    code_upper = (doc_code or "").strip().upper()
    expected_label = DOC_CODE_LABELS.get(code_upper, doc_code or "Chứng từ XNK")
    safe_doc = sanitize_untrusted_text(cleaned, max_chars=8000)
    messages = [
        {"role": "system", "content": OCR_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Expected Document Code: {doc_code} ({expected_label})\n\n<document_text>\n{safe_doc}\n</document_text>",
        },
    ]
    schema = DocumentOcrOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_mode=True, fast=True)
        if llm_fn is not None
        else complete_task("doc_ocr", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    if not resp or not (resp.get("ok") or resp.get("success")):
        err = (resp or {}).get("error") or "LLM không khả dụng"
        return {"ok": False, "rejected": False, "error": err, "data": {}, "meta": meta}

    parsed = parse_json_object(resp.get("content") or "")
    if parsed is None:
        return {"ok": False, "rejected": False, "error": "JSON OCR không hợp lệ.", "data": {}, "meta": meta}

    if parsed.get("is_trade_document") is False:
        reason = str(parsed.get("rejection_reason") or "Tài liệu không phải chứng từ Xuất Nhập Khẩu hợp lệ.").strip()
        return {"ok": False, "rejected": True, "error": reason, "data": {}, "meta": meta}

    detected_type = str(parsed.get("detected_doc_type") or "").strip()
    if code_upper and parsed.get("matches_expected_doc_type") is False and detected_type:
        reason = str(
            parsed.get("rejection_reason")
            or f"Sai loại chứng từ: file đính kèm là '{detected_type}', không khớp với '{expected_label}' ({code_upper})."
        ).strip()
        return {"ok": False, "rejected": True, "error": reason, "data": {}, "meta": meta}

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
        return {"ok": False, "rejected": True, "error": reason, "data": {}, "meta": meta}

    return {"ok": True, "rejected": False, "data": normalized, "model": meta["model"], "error": "", "meta": meta}
