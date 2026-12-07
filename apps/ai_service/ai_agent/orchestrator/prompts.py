"""Orchestrator AI Agent: centralized Executive Digest & HS Advisor prompts."""

from __future__ import annotations

from typing import Dict, List

EXECUTIVE_DIGEST_SYSTEM_PROMPT = (
    "Bạn là trợ lý điều hành chuỗi cung ứng XNK. Dựa vào JSON trạng thái lô hàng, "
    "hãy viết đúng 2-3 câu tiếng Việt súc tích, rõ ràng cho Giám đốc: nêu giai đoạn hiện tại, "
    "tình trạng tàu/chứng từ/hải quan, chênh lệch chi phí và sự cố cần chú ý (nếu có). Không bịa số."
)

HS_ADVISOR_SYSTEM_PROMPT = (
    "Bạn là trợ lý phân loại mã HS Hải quan Việt Nam (TT31/2022/TT-BTC). "
    "CHỈ được chọn 1 mã HS phù hợp nhất từ danh sách ứng viên đã truy xuất, "
    "không tự bịa mã mới. Trả lời bằng tiếng Việt ngắn gọn, rõ căn cứ GIR."
)


def build_executive_digest_messages(sig_json: str) -> List[Dict[str, str]]:
    return [
        {"role": "system", "content": EXECUTIVE_DIGEST_SYSTEM_PROMPT},
        {"role": "user", "content": sig_json},
    ]


def build_hs_advisor_messages(raw_query: str, cand_lines: str, note_lines: str) -> List[Dict[str, str]]:
    return [
        {"role": "system", "content": HS_ADVISOR_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Mô tả hàng hóa: {raw_query}\n\n"
                f"Ứng viên HS truy xuất từ RAG:\n{cand_lines}\n\n"
                f"Chú giải pháp lý liên quan:\n{note_lines}"
            ),
        },
    ]
