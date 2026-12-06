"""M1 Executive Case Digest v5 (cache-stable signature + 8s fast tier + deterministic rule fallback)."""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

from core.context_compactor import sanitize_untrusted_text, wrap_erp_facts
from core.llm_gateway import complete_task
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE, UNTRUSTED_DATA_RULE

logger = logging.getLogger("ai_service.case_agent.digest")

DIGEST_SYSTEM_PROMPT = (
    "Bạn là trợ lý điều hành chuỗi cung ứng Xuất Nhập Khẩu. Dựa vào JSON trạng thái lô hàng trong `<erp_facts>`, "
    "hãy viết đúng 2-4 câu tiếng Việt súc tích, rõ ràng cho Giám đốc điều hành theo nguyên tắc ưu tiên điểm nghẽn và ngoại lệ (Management by Exception).\n"
    f"{NO_TECHNICAL_LEAKAGE_RULE}\n"
    f"{UNTRUSTED_DATA_RULE}\n"
    "Quy tắc bắt buộc:\n"
    "1. Nêu giai đoạn hiện tại, tiến độ vận tải, chứng từ, hải quan, chi phí/LCV (hoặc xuất khẩu: giao hàng & biên lợi nhuận nếu là lô Export), kho và sự cố đang mở. Không bịa số liệu hoặc trạng thái.\n"
    "2. Nếu chênh lệch kho đã xử lý xong và PR/LCV đã ghi nhận giá vốn, KHÔNG khuyên kiểm đếm lại, lập PR, xử lý chênh lệch hoặc phân bổ LCV nữa.\n"
    "3. Khi `stage_gate.can_close` là đúng (đã đạt đủ tiêu chí Stage Gate theo dữ liệu và sẵn sàng đóng Case, kể cả khi PO đã đóng nghĩa vụ giao phần thiếu), PHẢI khẳng định rõ hồ sơ đã hoàn tất điều kiện và sẵn sàng đóng; TUYỆT ĐỐI KHÔNG nói hồ sơ bị chặn.\n"
    "4. Chỉ nêu vướng mắc từ lý do Stage Gate khi hồ sơ chưa đủ điều kiện đóng.\n"
    "5. Nếu tình trạng rủi ro là Healthy nhưng chưa đủ điều kiện đóng hồ sơ, làm rõ Healthy chỉ phản ánh rủi ro vận hành thấp chứ chưa thể đóng Case.\n"
    "6. Nếu PR chỉ là bản nháp hoặc chưa xác minh hiệu lực thì nói rõ PR chưa có hiệu lực nhập kho."
)


def _compact_actions_summary(overview: Dict[str, Any]) -> Dict[str, Any]:
    raw_actions = overview.get("action_items")
    if raw_actions is None:
        raw_actions = overview.get("upcoming_actions") or []
    open_cnt = 0
    in_prog_cnt = 0
    done_cnt = 0
    overdue_cnt = 0
    pending_titles: List[str] = []
    today_iso = datetime.now(timezone.utc).date().isoformat()
    for a in raw_actions:
        if not isinstance(a, dict):
            continue
        status = str(a.get("status") or "Open").strip()
        if status == "Completed":
            done_cnt += 1
        elif status == "In Progress":
            in_prog_cnt += 1
        elif status != "Cancelled":
            open_cnt += 1
        if status not in ("Completed", "Cancelled"):
            title = sanitize_untrusted_text(a.get("action") or a.get("action_title") or "", max_chars=90)
            if title and len(pending_titles) < 5:
                pending_titles.append(title)
            due = str(a.get("date") or a.get("due_date") or "")[:10]
            if due and due < today_iso:
                overdue_cnt += 1
    return {
        "open_count": open_cnt,
        "in_progress_count": in_prog_cnt,
        "completed_count": done_cnt,
        "overdue_count": overdue_cnt,
        "pending_titles": pending_titles,
    }


def _compact_next_steps(overview: Dict[str, Any]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for step in overview.get("next_steps") or []:
        if not isinstance(step, dict):
            continue
        if step.get("reason") or step.get("blocked"):
            out.append(
                {
                    "label": sanitize_untrusted_text(step.get("label") or "", max_chars=80),
                    "blocked": bool(step.get("blocked")),
                    "reason": sanitize_untrusted_text(step.get("reason") or "", max_chars=120),
                }
            )
            if len(out) >= 3:
                break
    return out


def build_digest_signature(overview: Dict[str, Any]) -> Dict[str, Any]:
    """Build compact, cache-stable digest signature v5 (excludes volatile action notes)."""
    header = overview.get("header") or {}
    lifecycle = overview.get("lifecycle") or {}
    ship = overview.get("shipment_summary") or {}
    docs = overview.get("document_readiness") or {}
    customs = overview.get("customs_readiness") or {}
    cost = overview.get("cost_summary") or {}
    wh = overview.get("warehouse_readiness") or {}
    exceptions = overview.get("open_exceptions") or []
    gate = (overview.get("quick_actions") or {}).get("stage_gate") or {}
    close_reasons = (overview.get("quick_actions") or {}).get("close_reasons") or []

    missing_names = [
        m.get("name") or m.get("code")
        for m in (docs.get("missing_urgent") or [])
        if m.get("name") or m.get("code")
    ]
    return {
        "digest_version": "m46-accept-v5",
        "status": header.get("status"),
        "case_id": header.get("case_id") or overview.get("case_id") or "",
        "trade_type": header.get("trade_type") or "Import",
        "health": header.get("health") or "Healthy",
        "current_stage": lifecycle.get("current_stage") or "PO",
        "delay_days": ship.get("delay_days") or 0,
        "shipment_status": ship.get("status") or "",
        "doc_pct": docs.get("percentage") or 0,
        "missing_urgent": missing_names[:3],
        "customs_status": customs.get("status") or "",
        "clearance_status": customs.get("clearance_status") or "",
        "currency": cost.get("currency") or "USD",
        "cost_variance_pct": cost.get("variance_pct") or 0,
        "lcv_id": cost.get("lcv_id") or "",
        "lcv_docstatus": cost.get("lcv_docstatus"),
        "lcv_capitalized": bool(cost.get("stock_cost_effective")),
        "capitalized_landed_cost": cost.get("capitalized_landed_cost"),
        "open_exceptions_count": exceptions.get("total_open", 0) if isinstance(exceptions, dict) else len(exceptions),
        "warehouse": {
            "receipt_name": wh.get("receipt_name"),
            "receiving_status": wh.get("receiving_status"),
            "inspection_completed": bool(wh.get("inspection_completed")),
            "discrepancy_alert": bool(wh.get("discrepancy_alert")),
            "discrepancy_resolved": bool(wh.get("discrepancy_resolved")),
            "expected_qty": wh.get("expected_qty"),
            "received_qty": wh.get("received_qty"),
            "damaged_qty": wh.get("damaged_qty"),
            "po_status": wh.get("po_status") or (wh.get("discrepancy_resolution") or {}).get("po_status") or "",
            "po_remaining_qty": 0.0 if (wh.get("po_status") == "Closed" or gate.get("can_close")) else wh.get("po_remaining_qty"),
            "stock_uom": wh.get("stock_uom"),
            "purchase_receipt": wh.get("purchase_receipt"),
            "pr_effective": bool(wh.get("stock_receipt_effective")),
            "warehouse_ready": bool(wh.get("warehouse_ready")),
        },
        "stage_gate": {
            "can_close": bool(gate.get("can_close")),
            "passed_count": gate.get("passed_count"),
            "total_count": gate.get("total_count"),
            "close_reasons": [sanitize_untrusted_text(r, max_chars=140) for r in close_reasons[:5]],
        },
        "actions_summary": _compact_actions_summary(overview),
        "next_steps_summary": _compact_next_steps(overview),
    }


def format_rule_fallback_digest(sig: Dict[str, Any]) -> str:
    """Deterministic Vietnamese executive digest when LLM is offline or Case is Closed."""
    if sig.get("status") in ("Closed", "Completed") or sig.get("current_stage") == "Closed":
        return (
            f"Hồ sơ {sig['case_id']} đã đóng; nghiệp vụ đã hoàn tất. "
            "AI chỉ hỗ trợ phân tích kết quả và tra cứu chứng từ, không đề xuất tiếp nhận hàng, lập PR hay thực hiện lại nghiệp vụ."
        )
    health_note = (
        f"{sig['health']} (rủi ro vận hành thấp)"
        if sig.get("health") == "Healthy" and not (sig.get("stage_gate") or {}).get("can_close")
        else sig["health"]
    )
    parts = [
        f"Lô hàng {sig['case_id']} ({sig['trade_type']}) đang ở giai đoạn {sig['current_stage']}, tình trạng rủi ro: {health_note}."
    ]
    if float(sig.get("delay_days") or 0) > 0:
        parts.append(f"Vận chuyển đang trễ {sig['delay_days']} ngày ({sig['shipment_status'] or 'Đang vận chuyển'}).")
    elif sig.get("shipment_status"):
        parts.append(f"Vận chuyển: {sig['shipment_status']}.")

    if sig.get("missing_urgent"):
        parts.append(f"Chứng từ đạt {sig['doc_pct']}%, đang thiếu khẩn: {', '.join(sig['missing_urgent'])}.")
    else:
        parts.append(f"Chứng từ đạt {sig['doc_pct']}%.")

    wh = sig.get("warehouse") or {}
    wh_note = ""
    if sig.get("trade_type") == "Import":
        if wh.get("discrepancy_resolved") and wh.get("pr_effective"):
            rem = wh.get("po_remaining_qty")
            wh_note = (
                f" Chênh lệch kiểm đếm đã xử lý, PR {wh.get('purchase_receipt') or ''} đã xác minh nhập kho"
                + (f" (còn {rem} {wh.get('stock_uom') or ''} trên PO)." if rem else ".")
            )
        elif wh.get("discrepancy_alert") and not wh.get("discrepancy_resolved"):
            wh_note = " Kho đang có chênh lệch kiểm đếm cần xử lý."
        elif not wh.get("inspection_completed"):
            wh_note = " Kho đang chờ kiểm đếm thực tế."

    lcv_note = ""
    if sig.get("trade_type") == "Import":
        if sig.get("lcv_capitalized"):
            lcv_note = f" LCV {sig.get('lcv_id') or ''} đã phân bổ vào giá vốn ({sig.get('currency')} {sig.get('capitalized_landed_cost')})."
        elif sig.get("lcv_id"):
            lcv_note = f" LCV {sig.get('lcv_id')} chưa ghi nhận giá vốn."

    parts.append(
        f"Hải quan: {sig['clearance_status'] or sig['customs_status'] or 'Đang xử lý'}; "
        f"chênh lệch chi phí {sig['cost_variance_pct']}%; có {sig['open_exceptions_count']} sự cố đang mở.{wh_note}{lcv_note}"
    )
    gate_info = sig.get("stage_gate") or {}
    reasons = gate_info.get("close_reasons") or []
    if gate_info.get("can_close"):
        p_cnt = gate_info.get("passed_count")
        t_cnt = gate_info.get("total_count")
        criteria_txt = f"{p_cnt}/{t_cnt} tiêu chí" if (p_cnt is not None and t_cnt) else "đủ tiêu chí"
        parts.append(f"Hồ sơ đã đạt {criteria_txt} Stage Gate và sẵn sàng để đóng.")
    elif reasons:
        parts.append("Stage Gate còn vướng: " + "; ".join(str(r) for r in reasons[:2]))
    else:
        pending = [a for a in sig.get("next_steps_summary", []) if a.get("reason")]
        if pending:
            parts.append("Bước xử lý: " + pending[0]["label"] + " — " + pending[0]["reason"])
    return " ".join(parts)


def generate_digest(
    overview: Dict[str, Any],
    *,
    llm_fn: Optional[Callable[..., Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Generate a concise 2-4 sentence executive digest with deterministic rule fallback."""
    sig = build_digest_signature(overview)
    sig_json = json.dumps(sig, sort_keys=True, ensure_ascii=False)
    payload_hash = hashlib.sha256(sig_json.encode("utf-8")).hexdigest()[:16]

    if sig.get("status") in ("Closed", "Completed") or sig.get("current_stage") == "Closed":
        return {
            "ok": True,
            "summary": format_rule_fallback_digest(sig),
            "source": "completed_case",
            "payload_hash": payload_hash,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "meta": {"model": "", "provider": "", "elapsed_ms": 0.0, "fallback_used": False},
        }

    messages = [
        {"role": "system", "content": DIGEST_SYSTEM_PROMPT},
        {"role": "user", "content": wrap_erp_facts(sig)},
    ]
    summary_text = ""
    source = "rule_fallback"
    meta = {"model": "", "provider": "", "elapsed_ms": 0.0, "fallback_used": False}
    try:
        resp = (
            llm_fn(messages, json_mode=False, fast=True)
            if llm_fn is not None
            else complete_task("case_digest", messages, json_mode=False)
        )
        if resp:
            meta = {
                "model": str(resp.get("model") or ""),
                "provider": str(resp.get("provider") or ""),
                "elapsed_ms": float(resp.get("elapsed_ms") or 0.0),
                "fallback_used": bool(resp.get("fallback_used")),
            }
        if resp and (resp.get("ok") or resp.get("success")) and str(resp.get("content") or "").strip():
            summary_text = str(resp["content"]).strip()
            source = "llm"
    except Exception as exc:
        logger.warning("[M1-Digest] LLM failed, using rule fallback: %s", exc)

    if not summary_text:
        summary_text = format_rule_fallback_digest(sig)
        source = "rule_fallback"

    return {
        "ok": True,
        "summary": summary_text,
        "source": source,
        "payload_hash": payload_hash,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "meta": meta,
    }
