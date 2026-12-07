"""Document & Contract AI Agent: centralized prompts and message builders."""

from __future__ import annotations

from typing import Dict, List

CONTRACT_ONBOARDING_SYSTEM_PROMPT = (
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

DOCUMENT_OCR_SYSTEM_PROMPT = (
    "Bạn là chuyên gia bóc tách chứng từ XNK (Commercial Invoice, Packing List, Bill of Lading, Hợp đồng, C/O). "
    "Trước tiên kiểm tra: (1) văn bản có phải chứng từ XNK/vận tải hợp lệ không, và "
    "(2) loại chứng từ thực tế trong văn bản có khớp với Expected Document Type được chỉ định không "
    "(ví dụ yêu cầu Bill of Lading DOC-BL mà file lại là Commercial Invoice hoặc Packing List thì phải đánh dấu false). "
    "Trả về DUY NHẤT một JSON object với các key: "
    "is_trade_document (boolean: false nếu là bảng điểm, CV, báo chí hoặc tài liệu không liên quan XNK), "
    "matches_expected_doc_type (boolean: false nếu file thuộc loại chứng từ XNK khác với Expected Document Type), "
    "detected_doc_type (tên loại chứng từ thực tế trong file, vd 'Commercial Invoice'), "
    "rejection_reason (chuỗi ngắn bằng tiếng Việt nếu is_trade_document=false hoặc matches_expected_doc_type=false), "
    "doc_number, packages (số nguyên tổng số kiện), gross_weight_kg (số), net_weight_kg (số), "
    "volume_cbm (số), total_amount (số), currency (vd USD), containers (mảng số cont), "
    "seals (mảng số seal), item_descriptions (mảng tên hàng). Để null nếu không có."
)


def build_contract_onboarding_messages(text: str) -> List[Dict[str, str]]:
    return [
        {"role": "system", "content": CONTRACT_ONBOARDING_SYSTEM_PROMPT},
        {"role": "user", "content": (text or "")[:8000]},
    ]


def build_document_ocr_messages(doc_code: str, expected_label: str, text: str) -> List[Dict[str, str]]:
    return [
        {"role": "system", "content": DOCUMENT_OCR_SYSTEM_PROMPT},
        {"role": "user", "content": f"Expected Document Code: {doc_code} ({expected_label})\n\n{(text or '')[:8000]}"},
    ]
