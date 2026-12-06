"""Customs Description Drafter: standardize commercial item descriptions for VN customs declarations."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel, Field

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE, UNTRUSTED_DATA_RULE, ZERO_MUTATION_RULE


class CustomsDraftItem(BaseModel):
    item_code: str = ""
    commercial_name: str
    standardized_description_vi: str
    standardized_description_en: str = ""
    missing_attributes: List[str] = Field(default_factory=list)
    specialized_inspection_flags: List[str] = Field(default_factory=list)


class CustomsDescriptionDraftOutput(BaseModel):
    items: List[CustomsDraftItem] = Field(default_factory=list)
    compliance_reminder: str = ""


CUSTOMS_DRAFTER_PROMPT = (
    "Bạn là chuyên gia AI Hỗ trợ Soạn Mô tả Hàng hóa Khai báo Hải quan Việt Nam trên VNACCS/VCIS "
    "(theo Điểm 1.78 & 2.69 Phụ lục II Thông tư 39/2018/TT-BTC, Nghị định 69/2018/NĐ-CP và Quyết định 18/2019/QĐ-TTg).\n"
    f"{UNTRUSTED_DATA_RULE}\n"
    f"{NO_TECHNICAL_LEAKAGE_RULE}\n"
    f"{ZERO_MUTATION_RULE}\n"
    "Nhiệm vụ: Chuẩn hóa tên thương mại của từng dòng hàng trong `<document_text>...</document_text>` thành bản nháp mô tả khai báo hải quan chuẩn xác:\n"
    "1. Cấu trúc chuẩn tiếng Việt (`standardized_description_vi`, SÚC TÍCH **<= 200 ký tự** để phù hợp giới hạn ô tên hàng VNACCS): "
    "`[Tên hàng cụ thể] + [Thành phần/Chất liệu/Công dụng/Thông số chính/Model/Hãng SX] + [Tình trạng: mới 100% hoặc hàng đã qua sử dụng]`. "
    "KHÔNG để danh từ mơ hồ đứng một mình (như 'linh kiện', 'phụ tùng', 'máy móc', 'phụ kiện') dễ gây bẻ luồng Vàng/Đỏ; nếu thiếu tên máy chủ/model/chất liệu/công suất, TUYỆT ĐỐI KHÔNG tự bịa mà ghi vào `missing_attributes`.\n"
    "2. Quy tắc **Hàng cũ / Đã qua sử dụng**: Nếu mô tả có dấu hiệu hàng đã qua sử dụng/tái chế (`used`, `second-hand`, `refurbished`, `cũ`), BẮT BUỘC ghi rõ cụm `\"hàng đã qua sử dụng\"` trong `standardized_description_vi` và thêm cảnh báo vào `specialized_inspection_flags` để chuyên viên kiểm tra danh mục cấm nhập (NĐ 69/2018) hoặc điều kiện tuổi máy móc <= 10 năm & chứng thư giám định theo **Quyết định 18/2019/QĐ-TTg**.\n"
    "3. Trường `standardized_description_en`: mô tả ngắn gọn tương đương bằng tiếng Anh khớp với Commercial Invoice / Packing List / Catalogue.\n"
    "4. Trường `specialized_inspection_flags`: nêu gợi ý kiểm tra chuyên ngành hoặc giấy phép cần rà soát nếu mặt hàng thuộc diện kiểm dịch, an toàn thực phẩm, hợp chuẩn/hợp quy, hiệu suất năng lượng, y tế, hóa chất, mật mã dân sự hoặc hàng có điều kiện (chỉ mang tính cảnh báo tham khảo cho chuyên viên).\n"
    "5. Chỉ trả về đúng 1 JSON object hợp lệ khớp schema."
)


def draft_customs_descriptions(
    items: List[Dict[str, Any]],
    trade_type: str = "Import",
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Draft standardized VN/EN customs descriptions and compliance flags for human review."""
    cleaned_items: List[Dict[str, str]] = []
    for it in (items or [])[:25]:
        if not isinstance(it, dict):
            continue
        cleaned_items.append(
            {
                "item_code": sanitize_untrusted_text(it.get("item_code") or "", max_chars=80),
                "item_name": sanitize_untrusted_text(it.get("item_name") or it.get("description") or "", max_chars=260),
                "description": sanitize_untrusted_text(it.get("description") or "", max_chars=500),
                "hs_code": sanitize_untrusted_text(it.get("approved_hs_code") or it.get("suggested_hs_code") or "", max_chars=20),
            }
        )

    if not cleaned_items:
        return {
            "ok": False,
            "items": [],
            "compliance_reminder": "",
            "meta": {},
            "error": "Không có dòng hàng nào để chuẩn hóa mô tả.",
        }

    messages = [
        {"role": "system", "content": CUSTOMS_DRAFTER_PROMPT},
        {
            "role": "user",
            "content": (
                f"Loại hình tờ khai: {sanitize_untrusted_text(trade_type, max_chars=30)}\n"
                f"<document_text>\n{json.dumps(cleaned_items, ensure_ascii=False)}\n</document_text>"
            ),
        },
    ]
    schema = CustomsDescriptionDraftOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("customs_draft_desc", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    parsed = parse_json_object(resp.get("content", "")) if resp and resp.get("success") else None
    if not parsed or not isinstance(parsed.get("items"), list):
        return {
            "ok": False,
            "items": [],
            "compliance_reminder": "",
            "meta": meta,
            "error": str((resp or {}).get("error") or "AI chưa tạo được mô tả khai báo hợp lệ."),
        }

    out_items: List[Dict[str, Any]] = []
    for row in parsed["items"][:25]:
        if not isinstance(row, dict):
            continue
        vi_desc = str(row.get("standardized_description_vi") or "").strip()[:800]
        if not vi_desc:
            continue
        out_items.append(
            {
                "item_code": str(row.get("item_code") or "").strip()[:80],
                "commercial_name": str(row.get("commercial_name") or "").strip()[:260],
                "standardized_description_vi": vi_desc,
                "standardized_description_en": str(row.get("standardized_description_en") or "").strip()[:600],
                "missing_attributes": [str(m).strip()[:120] for m in (row.get("missing_attributes") or []) if str(m or "").strip()][:10],
                "specialized_inspection_flags": [
                    str(f).strip()[:200] for f in (row.get("specialized_inspection_flags") or []) if str(f or "").strip()
                ][:8],
            }
        )

    return {
        "ok": True,
        "items": out_items,
        "compliance_reminder": str(parsed.get("compliance_reminder") or "").strip()[:600],
        "meta": meta,
        "error": "",
    }
