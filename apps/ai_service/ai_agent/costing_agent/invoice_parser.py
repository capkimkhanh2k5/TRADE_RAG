"""Cost Invoice Parser: extract draft Trade Cost Item rows from freight/local charge invoices."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from core.context_compactor import sanitize_untrusted_text
from core.json_utils import parse_json_object
from core.llm_gateway import complete_task
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE, UNTRUSTED_DATA_RULE, ZERO_MUTATION_RULE

ALLOWED_COST_TYPES = (
    "Freight",
    "Insurance",
    "Duty",
    "Tax",
    "Port",
    "Handling",
    "Storage",
    "Demurrage/Detention",
    "Trucking",
    "Broker Fee",
    "Other",
)


class ParsedCostLine(BaseModel):
    cost_type: Literal[
        "Freight",
        "Insurance",
        "Duty",
        "Tax",
        "Port",
        "Handling",
        "Storage",
        "Demurrage/Detention",
        "Trucking",
        "Broker Fee",
        "Other",
    ] = "Other"
    cost_description: str
    service_provider: str = ""
    invoice_number: str = ""
    invoice_date: str = ""
    currency: str = "USD"
    actual_cost: float = 0.0
    remarks: str = ""


class CostInvoiceParseOutput(BaseModel):
    invoice_number: str = ""
    invoice_date: str = ""
    service_provider: str = ""
    currency: str = "USD"
    items: List[ParsedCostLine] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


COST_INVOICE_PARSE_PROMPT = (
    "Bạn là chuyên gia AI bóc tách hóa đơn cước vận tải và phụ phí Logistics cho ERPNext.\n"
    f"{UNTRUSTED_DATA_RULE}\n"
    f"{NO_TECHNICAL_LEAKAGE_RULE}\n"
    f"{ZERO_MUTATION_RULE}\n"
    "Nhiệm vụ: Đọc nội dung hóa đơn/Debit Note trong `<document_text>...</document_text>` và bóc tách thành các dòng chi phí bản nháp.\n"
    "Quy tắc bắt buộc:\n"
    f"1. `cost_type` BẮT BUỘC chọn trong danh sách: {', '.join(ALLOWED_COST_TYPES)}. "
    "(Ví dụ: Ocean/Air Freight -> Freight; THC/D/O/CIC/LSS/CFS/Cảng -> Port hoặc Handling; Vận tải nội địa -> Trucking; "
    "Phí thông quan/dịch vụ khai thuê -> Broker Fee; Lưu bãi/lưu cont -> Demurrage/Detention hoặc Storage; Bảo hiểm -> Insurance; Thuế -> Duty hoặc Tax).\n"
    "2. CHỐNG TRÙNG LẶP: TUYỆT ĐỐI KHÔNG đưa các dòng tổng hợp (`Subtotal`, `Sub-total`, `Total`, `Grand Total`, `Tổng cộng`, `Cộng tiền hàng`, `Tổng tiền thanh toán`) vào mảng `items`; chỉ bóc từng dòng phí chi tiết.\n"
    "3. XỬ LÝ ĐA TIỀN TỆ & THUẾ VAT: Nếu hóa đơn hiển thị song song nguyên tệ (ví dụ USD) và tiền quy đổi (VND), chỉ lấy số tiền theo nguyên tệ khớp `currency` của hóa đơn và ghi tỷ giá/quy đổi vào `remarks`. "
    "Nếu dòng thuế VAT tách riêng thì tách thành dòng `Tax` (hoặc ghi chú rõ nếu đã gồm VAT); các khoản **Chi hộ (Disbursement/On-behalf)** ghi chú rõ `Chi hộ` trong `remarks` để kế toán đối chiếu hóa đơn gốc.\n"
    "4. Giữ nguyên số tiền thực tế (`actual_cost` >= 0); không bịa số hóa đơn, ngày hoặc nhà cung cấp nếu không thấy trên chứng từ.\n"
    "5. Chỉ trả về đúng 1 JSON object hợp lệ khớp schema."
)


def parse_cost_invoice(
    invoice_text: str,
    default_currency: str = "USD",
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Parse logistics invoice/debit-note text into draft Trade Cost Item rows."""
    clean_text = sanitize_untrusted_text(invoice_text, max_chars=8000).strip()
    if not clean_text:
        return {
            "ok": False,
            "invoice_number": "",
            "invoice_date": "",
            "service_provider": "",
            "currency": default_currency or "USD",
            "items": [],
            "warnings": ["Nội dung hóa đơn trống."],
            "meta": {},
            "error": "Empty invoice text",
        }

    fallback_cur = (default_currency or "USD").strip().upper()[:10]
    messages = [
        {"role": "system", "content": COST_INVOICE_PARSE_PROMPT},
        {
            "role": "user",
            "content": (
                f"Đồng tiền mặc định của bảng chi phí: {fallback_cur}\n"
                f"<document_text>\n{clean_text}\n</document_text>"
            ),
        },
    ]
    schema = CostInvoiceParseOutput.model_json_schema()
    resp = (
        llm_fn(messages, json_schema=schema)
        if llm_fn is not None
        else complete_task("cost_invoice_parse", messages, json_schema=schema, json_mode=True)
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
            "invoice_number": "",
            "invoice_date": "",
            "service_provider": "",
            "currency": fallback_cur,
            "items": [],
            "warnings": [],
            "meta": meta,
            "error": str((resp or {}).get("error") or "Không bóc tách được dòng chi phí hợp lệ từ hóa đơn."),
        }

    top_inv = str(parsed.get("invoice_number") or "").strip()[:80]
    top_date = str(parsed.get("invoice_date") or "").strip()[:20]
    top_provider = str(parsed.get("service_provider") or "").strip()[:140]
    top_cur = (str(parsed.get("currency") or fallback_cur).strip().upper() or fallback_cur)[:10]

    clean_items: List[Dict[str, Any]] = []
    allowed_set = set(ALLOWED_COST_TYPES)
    for row in parsed["items"][:40]:
        if not isinstance(row, dict):
            continue
        desc = str(row.get("cost_description") or "").strip()[:200]
        if not desc:
            continue
        ctype = str(row.get("cost_type") or "Other").strip()
        if ctype not in allowed_set:
            ctype = "Other"
        try:
            amt = max(0.0, round(float(row.get("actual_cost") or 0.0), 4))
        except (TypeError, ValueError):
            amt = 0.0
        clean_items.append(
            {
                "cost_type": ctype,
                "cost_description": desc,
                "service_provider": (str(row.get("service_provider") or top_provider).strip())[:140],
                "invoice_number": (str(row.get("invoice_number") or top_inv).strip())[:80],
                "invoice_date": (str(row.get("invoice_date") or top_date).strip())[:20],
                "currency": (str(row.get("currency") or top_cur).strip().upper() or top_cur)[:10],
                "actual_cost": amt,
                "remarks": str(row.get("remarks") or "").strip()[:300],
            }
        )

    warnings = [str(w).strip()[:300] for w in (parsed.get("warnings") or []) if str(w or "").strip()][:10]
    return {
        "ok": True,
        "invoice_number": top_inv,
        "invoice_date": top_date,
        "service_provider": top_provider,
        "currency": top_cur,
        "items": clean_items,
        "warnings": warnings,
        "meta": meta,
        "error": "",
    }
