"""Document Checklist & Incoterms Advisor: identify missing or conditional trade documents."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from core.context_compactor import compact_erp_facts, wrap_erp_facts
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.markdown_renderer import markdown_to_safe_html
from core.prompt_policy import CORE_SAFETY_POLICY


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
    "Bạn là chuyên gia AI Rà soát Bộ Chứng từ Xuất Nhập Khẩu theo Incoterms® 2020, Thông tư 38/2015 & 39/2018/TT-BTC, Thông tư 33/2023/TT-BTC và Nghị định 69/2018/NĐ-CP.\n"
    f"{CORE_SAFETY_POLICY}\n"
    "Nhiệm vụ: Dựa vào loại hình (`trade_type`), điều kiện giao hàng (`incoterm`), phương thức vận chuyển (`shipping_mode`), "
    "nước đi/đến, phương thức thanh toán (nếu có), danh sách mặt hàng và danh sách chứng từ hiện có trong `<erp_facts>` để chỉ ra các chứng từ còn thiếu, sai lệch điều kiện hoặc cần bổ sung.\n"
    "Quy tắc chuyên môn bắt buộc:\n"
    "1. **Đối chiếu Incoterms® 2020 (ICC):**\n"
    "   - **CIF** (chỉ dùng đường biển/thủy nội địa): Người bán bắt buộc mua bảo hiểm tối thiểu **Institute Cargo Clauses (C)** (phải có Chứng thư/Đơn bảo hiểm).\n"
    "   - **CIP** (mọi phương thức): Người bán bắt buộc mua bảo hiểm mức cao nhất **Institute Cargo Clauses (A)** (All Risks).\n"
    "   - **EXW / DDP:** Cảnh báo rủi ro thông quan nếu điều kiện **EXW** buộc người mua nước ngoài tự khai hải quan xuất khẩu tại nước bán (khuyên dùng FCA), hoặc **DDP** buộc người bán nước ngoài đứng tên thông quan & nộp thuế nhập khẩu/VAT tại Việt Nam khi chưa có pháp nhân.\n"
    "   - Cảnh báo nếu chọn sai phương thức (ví dụ dùng FOB/CFR/CIF cho hàng Air hoặc hàng Container thay vì FCA/CPT/CIP).\n"
    "2. **Bộ hồ sơ hải quan & Xuất xứ C/O (TT 38/2015, TT 39/2018, TT 33/2023/TT-BTC):** Bộ lõi gồm Hợp đồng/PO, Commercial Invoice, Packing List, Vận đơn (B/L hoặc AWB), Tờ khai; bổ sung C/O ưu đãi đúng tuyến FTA (ASEAN -> **Form D / e-Form D**, Trung Quốc -> **Form E**, Hàn Quốc -> **AK/VK**, Nhật Bản -> **AJ/VJ/RCEP**, EU/UK -> **EUR.1 / Tự chứng nhận REX**, khối **CPTPP** -> chứng từ xuất xứ CPTPP) kèm lưu ý khớp 100% thông tin với Invoice và B/L.\n"
    "3. **Chứng từ chuyên ngành & Đặc thù (NĐ 69/2018/NĐ-CP):** Gợi ý theo tính chất hàng hóa (nếu là hóa chất/pin/DG -> **MSDS**; hàng có pallet/kiện gỗ -> **Chứng thư hun trùng ISPM-15**; nông sản/thực phẩm -> Kiểm dịch thực vật/động vật, ATTP, **CFS**; máy móc thiết bị/điện tử -> Tài liệu kỹ thuật/Catalogue, kiểm tra chất lượng/hiệu suất năng lượng; hàng có điều kiện -> Giấy phép NK/XK).\n"
    "4. **Thanh toán L/C (UCP 600):** Nếu đầu vào có thanh toán L/C, nhắc kiểm tra tính thống nhất nghiêm ngặt giữa các chứng từ theo chuẩn UCP 600 để tránh ngân hàng bắt bất hợp lệ (Discrepancy).\n"
    "5. Không lặp lại chứng từ đã ở trạng thái `Verified` đầy đủ trừ khi cần cảnh báo hết hạn (`Expired`) hoặc sai lệch kiểm tra chéo.\n"
    "6. `summary_markdown`: trình bày Markdown tiếng Việt ngắn gọn với tiêu đề `##`. Chỉ trả về đúng 1 JSON object hợp lệ khớp schema."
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
