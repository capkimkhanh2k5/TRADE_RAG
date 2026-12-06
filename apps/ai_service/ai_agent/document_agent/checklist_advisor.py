"""Document Checklist & Incoterms Advisor: identify missing or conditional trade documents."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from core.context_compactor import compact_erp_facts, wrap_erp_facts
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html
from core.prompt_policy import COMMON_ERP_POLICY


class ChecklistAdviceItem(BaseModel):
    document_code: str = ""
    document_name: str
    priority: Literal["Mandatory", "Recommended", "Conditional"] = "Recommended"
    reason: str
    stage_needed: str = ""


class DocumentChecklistAdviceOutput(BaseModel):
    summary_markdown: str
    missing_or_recommended: List[ChecklistAdviceItem] = Field(default_factory=list)
    compliance_notes: List[str] = Field(default_factory=list)


DOC_CHECKLIST_ADVISE_PROMPT = (
    "Bạn là chuyên gia AI Rà soát Bộ Chứng từ Xuất Nhập Khẩu & Điều kiện Incoterms trên ERPNext.\n"
    f"{COMMON_ERP_POLICY}\n"
    "Nhiệm vụ: Dựa vào loại hình (`trade_type`), điều kiện giao hàng (`incoterm`), phương thức vận chuyển (`shipping_mode`), "
    "tuyến nước đi/đến, danh sách mặt hàng và danh sách chứng từ hiện có trong `<erp_facts>` để chỉ ra các chứng từ còn thiếu hoặc cần bổ sung.\n"
    "Quy tắc chuyên môn:\n"
    "1. Kiểm tra tính đồng bộ với Incoterms (ví dụ: CIF/CIP bắt buộc phải có chứng từ Bảo hiểm; FOB/EXW cần lưu ý chứng từ vận tải/cước tương ứng).\n"
    "2. Gợi ý các chứng từ đặc thù theo mặt hàng và thị trường (C/O Form D/E/AK/EUR.1/CPTPP, Kiểm dịch thực vật/động vật, Chứng nhận chất lượng CQ, Hun trùng ISPM15 nếu có kiện gỗ, Giấy phép NK/XK nếu hàng hóa có điều kiện).\n"
    "3. Không lặp lại chứng từ đã ở trạng thái Verified/Uploaded đủ điều kiện trừ khi cần cảnh báo hết hạn hoặc sai sót.\n"
    "4. `summary_markdown`: trình bày Markdown tiếng Việt ngắn gọn với tiêu đề `##`.\n"
    "5. Chỉ trả về đúng 1 JSON object hợp lệ khớp schema."
)


def advise_document_checklist(
    case_facts: Dict[str, Any],
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Advise missing or conditional trade documents from Trade Case + existing checklist."""
    compacted = compact_erp_facts(case_facts, task="document_checklist")
    messages = [
        {"role": "system", "content": DOC_CHECKLIST_ADVISE_PROMPT},
        {
            "role": "user",
            "content": (
                "Nhiệm vụ: Đánh giá bộ chứng từ hiện tại và đề xuất các chứng từ còn thiếu hoặc cần lưu ý theo Incoterms/mặt hàng.\n\n"
                f"{wrap_erp_facts(compacted)}"
            ),
        },
    ]

    schema = DocumentChecklistAdviceOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("doc_checklist_advise", messages, json_schema=schema, json_mode=True)
    )
    meta = {
        "model": str((resp or {}).get("model") or ""),
        "provider": str((resp or {}).get("provider") or ""),
        "elapsed_ms": float((resp or {}).get("elapsed_ms") or 0.0),
        "fallback_used": bool((resp or {}).get("fallback_used")),
    }
    parsed = parse_json_object(resp.get("content", "")) if resp and resp.get("success") else None
    if not parsed or not isinstance(parsed.get("summary_markdown"), str) or not parsed["summary_markdown"].strip():
        return {
            "ok": False,
            "summary_markdown": "",
            "summary_html": "",
            "missing_or_recommended": [],
            "compliance_notes": [],
            "meta": meta,
            "error": str((resp or {}).get("error") or "AI chưa trả được tư vấn checklist chứng từ hợp lệ."),
        }

    md = parsed["summary_markdown"][:10000].strip()
    valid_priorities = {"Mandatory", "Recommended", "Conditional"}
    recs: List[Dict[str, str]] = []
    for item in (parsed.get("missing_or_recommended") if isinstance(parsed.get("missing_or_recommended"), list) else [])[:20]:
        if not isinstance(item, dict):
            continue
        doc_name = str(item.get("document_name") or "").strip()[:140]
        if not doc_name:
            continue
        prio = str(item.get("priority") or "Recommended").strip()
        if prio not in valid_priorities:
            prio = "Recommended"
        recs.append(
            {
                "document_code": str(item.get("document_code") or "").strip()[:40],
                "document_name": doc_name,
                "priority": prio,
                "reason": str(item.get("reason") or "").strip()[:400],
                "stage_needed": str(item.get("stage_needed") or "").strip()[:80],
            }
        )
    notes = [str(n).strip()[:300] for n in (parsed.get("compliance_notes") or []) if str(n or "").strip()][:10]
    return {
        "ok": True,
        "summary_markdown": md,
        "summary_html": markdown_to_safe_html(md),
        "missing_or_recommended": recs,
        "compliance_notes": notes,
        "meta": meta,
        "error": "",
    }
