"""8-digit leaf HS candidate comparison agent (moved from logistics_wizard orchestrator)."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task

HS_COMPARISON_SYSTEM_PROMPT = (
    "Bạn là chuyên gia phân loại hàng hóa theo Biểu thuế Xuất nhập khẩu Việt Nam "
    "(AHTN / Thông tư 31/2022/TT-BTC) và Quy tắc Tổng quát Giải thích (GRI 1–GRI 6).\n"
    "Nhiệm vụ: Nhận mô tả hàng hóa (`product_query`), kết luận pháp lý (`recommended_hs_code`, `legal_summary`) "
    "và danh sách các ứng viên MÃ HS 8 CHỮ SỐ CUỐI CÙNG (`candidates_8_digit`), hãy đối chiếu từng ứng viên "
    "và trả về DUY NHẤT 1 JSON object theo đúng cấu trúc:\n"
    '{"items": [{"hs_code": "<mã 8 chữ số ASCII nguyên gốc từ đầu vào>", '
    '"verdict": "Phù hợp nhất" | "Cần kiểm tra thêm" | "Chưa khớp", '
    '"matched": "1 câu ngắn nêu rõ thuộc tính thực tế của hàng hóa KHỚP yếu tố nào ở nhóm/phân nhóm/nhánh/mã 8 số này", '
    '"exclusion_reason": "CHỈ ĐIỀN KHI `is_residual=true` VÀ `verdict` khác `Chưa khớp`: giải thích ngắn gọn (1–2 câu) theo PHÂN TẦNG TỪ TRÊN XUỐNG DƯỚI tại sao hàng hóa rơi vào mã phần dư (\'Loại khác\'): (1) loại trừ các nhánh cấp trên cạnh tranh trong `other_branch_contexts`, và (2) gom nhóm loại trừ các chủng loại đặc thù cùng nhánh thay vì liệt kê dài dòng từng mã khi bảng có nhiều mã (nêu gọn nhóm/dải mã tiêu biểu từ `sibling_specific_codes` và `sibling_total_count`). Nếu `is_residual=false` hoặc mã đã bị loại (`verdict=Chưa khớp`), BẮT BUỘC trả chuỗi rỗng \\"\\".", '
    '"unmatched": "CHỈ nêu điểm MÂU THUẪN trực tiếp hoặc TIÊU CHÍ BIỂU THUẾ BẮT BUỘC CÒN THIẾU giữa mô tả hàng hóa và cấu trúc phân cấp của mã HS này (mâu thuẫn về bản chất hàng hóa, vật liệu, công năng, thông số kỹ thuật, trạng thái trình bày/lắp ráp, hoặc ngưỡng định lượng). TUYỆT ĐỐI KHÔNG viết lời nhắc quy trình nghiệp vụ chung chung (như nhắc đối chiếu chứng từ trước khi khai báo). Nếu hàng hóa khớp hoàn toàn các điều kiện hiện có của mã này, BẮT BUỘC trả chuỗi rỗng \\"\\"."}]}\n'
    "NGUYÊN TẮC BẮT BUỘC:\n"
    "1. Context Primacy (Chỉ dùng dữ kiện đầu vào): Chỉ căn cứ vào dữ kiện có thật trong `product_query`, `legal_summary` và dữ liệu phân cấp từng ứng viên (`heading_text`, `subheading_text`, `branch_context`, `other_branch_contexts`, `sibling_total_count`, `sibling_specific_codes`, `leaf_description`). Tuyệt đối không suy diễn hoặc bịa thuộc tính kỹ thuật không có trong đầu vào.\n"
    "2. Anti-Drift (Nhất quán với lõi pháp lý): Nếu `recommended_hs_code` đã được xác định, ứng viên trùng mã này phải giữ `verdict=\"Phù hợp nhất\"` và nhất quán với `legal_summary`; không tự đảo kết luận của hệ thống.\n"
    "3. Đối chiếu phân tầng (GRI 1 & GRI 6): Kiểm tra tuần tự từ Nhóm 4 số -> Phân nhóm 6 số -> Nhánh biểu thuế (`branch_context`) -> Mô tả dòng 8 số (`leaf_description`). Chỉ cần không khớp ở cấp trên hoặc nhánh là đủ kết luận `Chưa khớp`."
)


def _hs_digits_only(code: Any) -> str:
    return "".join(ch for ch in str(code or "") if ch.isdigit())


def _sanitize_unmatched_text(text: str) -> str:
    t = " ".join(str(text or "").split()).strip()
    if not t:
        return ""
    lower = t.lower()
    non_mismatch_markers = (
        "cán bộ xnk",
        "đối chiếu chứng từ",
        "xác nhận trước khi khai báo",
        "chưa có yếu tố chưa khớp",
        "không có điểm chưa khớp",
        "không phát hiện điểm chưa khớp",
        "không có yếu tố nào chưa khớp",
        "không có điểm nào chưa khớp",
        "không có mâu thuẫn",
        "không có sai khác",
    )
    if any(m in lower for m in non_mismatch_markers):
        return ""
    return t


def compare_hs_candidates(
    *,
    product_query: str,
    recommended_hs_code: str,
    legal_summary: str,
    candidates_8_digit: List[Dict[str, Any]],
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Compare up to 4 8-digit leaf HS codes using hierarchy and sibling exclusions."""
    if not candidates_8_digit:
        return {"ok": True, "items": {}, "meta": {}}

    messages = [
        {"role": "system", "content": HS_COMPARISON_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": json.dumps(
                {
                    "product_query": sanitize_untrusted_text(product_query, max_chars=800),
                    "recommended_hs_code": _hs_digits_only(recommended_hs_code),
                    "legal_summary": sanitize_untrusted_text(legal_summary, max_chars=1200),
                    "candidates_8_digit": candidates_8_digit,
                },
                ensure_ascii=False,
            ),
        },
    ]
    res = llm_fn(messages) if llm_fn is not None else complete_task("hs_compare", messages, json_mode=True)
    meta = {
        "model": str((res or {}).get("model") or ""),
        "provider": str((res or {}).get("provider") or ""),
        "elapsed_ms": float((res or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((res or {}).get("fallback_used")),
    }
    if not res or not res.get("success") or not res.get("content"):
        return {"ok": False, "items": {}, "error": str((res or {}).get("error") or "hs_compare failed"), "meta": meta}

    parsed = parse_json_object(res["content"])
    if not isinstance(parsed, dict) or not isinstance(parsed.get("items"), list):
        return {"ok": False, "items": {}, "error": "Invalid HS comparison JSON", "meta": meta}

    out: Dict[str, Dict[str, str]] = {}
    for it in parsed["items"]:
        if not isinstance(it, dict):
            continue
        code_digits = _hs_digits_only(it.get("hs_code") or it.get("hs_code_8") or "")
        if code_digits:
            out[code_digits] = {
                "verdict": str(it.get("verdict") or "").strip(),
                "matched": str(it.get("matched") or "").strip(),
                "exclusion_reason": str(it.get("exclusion_reason") or "").strip(),
                "unmatched": _sanitize_unmatched_text(it.get("unmatched") or ""),
            }
    return {"ok": True, "items": out, "error": "", "meta": meta}
