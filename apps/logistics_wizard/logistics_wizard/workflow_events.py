"""Thông báo theo chuyển trạng thái; không gọi LLM, không tự phê duyệt."""
import frappe


def notify(case_id, event, **details):
    if case_id:
        frappe.publish_realtime("m46_workflow_updated", dict(case_id=case_id, event=event, **details),
            doctype="Trade Case", docname=case_id, after_commit=True)


def shipment_updated(doc, method=None):
    old = doc.get_doc_before_save()
    if old and old.status == doc.status and old.get('ata') == doc.get('ata'):
        return
    if doc.status == 'Completed' and doc.get('ata'):
        notify(doc.trade_case, "warehouse_receiving", message="Hàng đã đến đích; kiểm tra và lập phiếu tiếp nhận kho.")


def warehouse_updated(doc, method=None):
    old = doc.get_doc_before_save()
    fields = ("received_qty", "damaged_qty", "container_seal_intact", "inspected_at", "purchase_receipt", "resolution_snapshot")
    if old and all(old.get(k) == doc.get(k) for k in fields):
        return
    notify(doc.trade_case, "warehouse_discrepancy" if doc.discrepancy_alert else "warehouse_updated", receipt=doc.name)


def action_updated(doc, method=None):
    old = doc.get_doc_before_save()
    if old and old.status != doc.status:
        # Tiến độ và blocker được đọc lại từ ERP; hoàn thành việc không tự đóng sự cố.
        notify(doc.trade_case, "action_progress", action=doc.name, status=doc.status)
