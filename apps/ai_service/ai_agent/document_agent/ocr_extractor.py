"""M3 Document OCR Entity Extraction (Commercial Invoice, Packing List, Bill of Lading)."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE, UNTRUSTED_DATA_RULE

OCR_SYSTEM_PROMPT = (
    "Bạn là chuyên gia bóc tách thực thể chứng từ Xuất Nhập Khẩu (Commercial Invoice, Packing List, Bill of Lading / Air Waybill).\n"
    f"{UNTRUSTED_DATA_RULE}\n"
    f"{NO_TECHNICAL_LEAKAGE_RULE}\n"
    "Quy tắc trích xuất & chuẩn hóa dữ liệu:\n"
    "1. Đơn vị trọng lượng: chuẩn hóa `gross_weight_kg` và `net_weight_kg` về đơn vị **kg** "
    "(nếu chứng từ ghi `MT`/`TON`/`Tấn` thì nhân 1000; nếu ghi `LBS`/`Pound` thì nhân 0.453592). Giữ `volume_cbm` theo đơn vị m³ (CBM).\n"
    "2. Container & Seal: số container theo chuẩn **ISO 6346** gồm 4 chữ cái + 7 chữ số (ví dụ `MSKU1234567`); KHÔNG nhầm số Booking hoặc số Vận đơn thành số container.\n"
    "3. Theo loại chứng từ (`doc_code`): Vận đơn (B/L, AWB) thường không có giá trị thương mại `total_amount` -> để `null`; Commercial Invoice (CI) thường không có `seals` -> để mảng rỗng `[]`. TUYỆT ĐỐI không bịa hoặc suy diễn số liệu không có trong văn bản.\n"
    "4. Trả về DUY NHẤT một JSON object hợp lệ với các key: "
    "doc_number, packages (số nguyên tổng số kiện), gross_weight_kg (số kg), net_weight_kg (số kg), "
    "volume_cbm (số m3), total_amount (số), currency (mã ISO 3 ký tự vd USD/EUR/VND), containers (mảng số cont), "
    "seals (mảng số seal), item_descriptions (mảng tên/mô tả hàng). Để `null` nếu không có."
)


class DocumentOcrOutput(BaseModel):
    model_config = ConfigDict(extra="ignore")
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
        return {"ok": False, "error": "Nội dung chứng từ quá ngắn để bóc tách OCR.", "data": {}}

    safe_doc = sanitize_untrusted_text(cleaned, max_chars=8000)
    messages = [
        {"role": "system", "content": OCR_SYSTEM_PROMPT},
        {"role": "user", "content": f"Document Code: {doc_code}\n\n<document_text>\n{safe_doc}\n</document_text>"},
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
        return {"ok": False, "error": err, "data": {}, "meta": meta}

    parsed = parse_json_object(resp.get("content") or "")
    if parsed is None:
        return {"ok": False, "error": "JSON OCR không hợp lệ.", "data": {}, "meta": meta}

    normalized = normalize_extracted_doc(parsed, doc_code=doc_code)
    return {"ok": True, "data": normalized, "model": meta["model"], "meta": meta}
