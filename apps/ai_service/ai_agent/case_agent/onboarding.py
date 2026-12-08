"""M1 Smart Case Onboarding: extract Trade Case fields from contract/PO text."""

from __future__ import annotations

import io
import logging
from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE, UNTRUSTED_DATA_RULE

logger = logging.getLogger("ai_service.case_agent.onboarding")

VALID_TRADE_TYPES = {"Import", "Export"}
VALID_MODES = {"Ocean", "Air", "Land"}
VALID_INCOTERMS = {"EXW", "FCA", "FAS", "FOB", "CFR", "CIF", "CPT", "CIP", "DAP", "DPU", "DDP"}
MAX_CONTRACT_BYTES = 5 * 1024 * 1024

ONBOARDING_SYSTEM_PROMPT = (
    "Bạn là chuyên gia chứng từ Xuất Nhập Khẩu. Trước tiên kiểm tra xem văn bản trong `<document_text>` có phải là "
    "Hợp đồng ngoại thương, Purchase Order (PO), Proforma/Commercial Invoice, Packing List hay Vận đơn (B/L, AWB) không.\n"
    f"{UNTRUSTED_DATA_RULE}\n"
    f"{NO_TECHNICAL_LEAKAGE_RULE}\n"
    "Quy tắc phân tích hợp đồng/chứng từ:\n"
    "1. Xác định chiều giao dịch (`trade_type`) và Đối tác nước ngoài (`partner_name`) theo góc nhìn doanh nghiệp Việt Nam: "
    "nếu cảng/địa điểm đích ở Việt Nam (như Cát Lái, Hải Phòng, Đà Nẵng, Nội Bài, Tân Sơn Nhất, Vietnam) -> `Import` và `partner_name` là Người bán/Exporter; "
    "nếu cảng/địa điểm đi ở Việt Nam -> `Export` và `partner_name` là Người mua/Consignee; nếu không đủ căn cứ xác định rõ thì nêu cảnh báo vào `warnings`.\n"
    "2. Xác định `shipping_mode`: `Ocean` nếu có B/L, vessel, container (20GP/40GP/40HC), CY/CFS; `Air` nếu có AWB/MAWB/HAWB, airport, flight; `Land` nếu vận tải bộ/cửa khẩu.\n"
    "3. Trường `order_amount`: lấy **Tổng giá trị hợp đồng/hóa đơn (Total Amount)**; TUYỆT ĐỐI không lấy nhầm số tiền đặt cọc (Deposit/Advance), đơn giá 1 sản phẩm hay tiền thuế tách riêng.\n"
    "4. Trả về DUY NHẤT một JSON object với các key: "
    "is_trade_document (boolean: false nếu là bảng điểm, CV, báo chí hoặc tài liệu không liên quan XNK), "
    "rejection_reason (chuỗi giải thích ngắn bằng tiếng Việt nếu is_trade_document=false), "
    "trade_type ('Import' hoặc 'Export'), partner_name, contract_no, incoterm (chuẩn Incoterms 2020: EXW/FCA/FAS/FOB/CFR/CIF/CPT/CIP/DAP/DPU/DDP), "
    "shipping_mode ('Ocean'/'Air'/'Land'), origin_port, destination_port, origin_country, "
    "destination_country, currency (mã ISO 3 ký tự vd USD/EUR/VND), order_amount (số), payment_terms, "
    "expected_items (mảng {item_name, qty, uom, amount}), confidence (0..1), warnings (mảng chuỗi). "
    "Không bịa số liệu nếu văn bản không nêu; nếu is_trade_document=false thì để trống các trường XNK."
)


class OnboardingItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    item_name: str = ""
    qty: float = 0.0
    uom: str = ""
    amount: float = 0.0


class OnboardingExtractionOutput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    is_trade_document: bool = True
    rejection_reason: str = ""
    trade_type: str = "Import"
    partner_name: str = ""
    contract_no: str = ""
    incoterm: str = ""
    shipping_mode: str = "Ocean"
    origin_port: str = ""
    destination_port: str = ""
    origin_country: str = ""
    destination_country: str = ""
    currency: str = "USD"
    order_amount: float = 0.0
    payment_terms: str = ""
    expected_items: List[OnboardingItem] = Field(default_factory=list)
    confidence: float = 0.8
    warnings: List[str] = Field(default_factory=list)


def extract_text_from_contract_bytes(content: bytes, filename: str = "") -> str:
    """Extract plain text from uploaded .txt/.md/.csv or .pdf contract bytes."""
    if not content:
        raise ValueError("File nội dung rỗng, không thể trích xuất.")
    if len(content) > MAX_CONTRACT_BYTES:
        raise ValueError("File vượt quá giới hạn 5 MB.")
    ext = (filename.rsplit(".", 1)[-1].lower() if "." in filename else "").strip()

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


def normalize_onboarding_payload(raw_data: Dict[str, Any]) -> Dict[str, Any]:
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


def parse_contract_text(
    contract_text: str,
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Extract structured Trade Case fields from contract/PO text."""
    text = (contract_text or "").strip()
    if len(text) < 20:
        return {
            "ok": False,
            "error": "Nội dung hợp đồng quá ngắn (< 20 ký tự) để bóc tách.",
            "fields": {},
            "source": "validation",
        }

    safe_doc = sanitize_untrusted_text(text, max_chars=8000)
    messages = [
        {"role": "system", "content": ONBOARDING_SYSTEM_PROMPT},
        {"role": "user", "content": f"<document_text>\n{safe_doc}\n</document_text>"},
    ]
    schema = OnboardingExtractionOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_mode=True, fast=True)
        if llm_fn is not None
        else complete_task("case_onboarding", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    if not resp or not (resp.get("ok") or resp.get("success")):
        err = (resp or {}).get("error") or "LLM không khả dụng"
        return {"ok": False, "error": err, "fields": {}, "source": "llm_error", "meta": meta}

    parsed = parse_json_object(resp.get("content") or "")
    if parsed is None:
        return {"ok": False, "error": "LLM trả về JSON không hợp lệ.", "fields": {}, "source": "parse_error", "meta": meta}

    if parsed.get("is_trade_document") is False:
        reason = str(parsed.get("rejection_reason") or "Tài liệu không phải hợp đồng/PO hoặc chứng từ Xuất Nhập Khẩu.").strip()
        return {"ok": False, "error": reason, "fields": {}, "source": "validation", "meta": meta}

    normalized = normalize_onboarding_payload(parsed)
    has_core_signal = any(
        [
            normalized["partner_name"],
            normalized["incoterm"],
            normalized["contract_no"],
            normalized["order_amount"] > 0,
            normalized["origin_port"],
            normalized["destination_port"],
        ]
    )
    if not has_core_signal:
        reason = str(parsed.get("rejection_reason") or "Không tìm thấy thông tin hợp đồng/PO hoặc lô hàng XNK trong tài liệu.").strip()
        return {"ok": False, "error": reason, "fields": {}, "source": "validation", "meta": meta}

    return {
        "ok": True,
        "fields": normalized,
        "model": meta["model"],
        "source": "llm",
        "meta": meta,
    }
