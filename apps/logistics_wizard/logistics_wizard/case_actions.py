"""M4–M6 next steps shared by Overview and Copilot; navigation never mutates data."""
import frappe

DISCREPANCY_POLICY = "Chưa có chính sách phê duyệt chênh lệch kho: cần đối soát số thiếu/hỏng, chứng từ ERPNext và thẩm quyền chấp thuận. Hoàn thành Action không thay thế điều kiện nhập kho."


def next_steps(overview):
    cid = overview["case_id"]
    header = overview["header"]
    if header.get("status") in ("Closed", "Completed", "Cancelled") or (overview.get("lifecycle") or {}).get("current_stage") == "Closed":
        # Terminal Cases expose existing evidence only, never a new receiving cycle.
        return [dict(id="review:" + d["name"], label="Tra cứu " + d["doctype"], kind="form",
                     doctype=d["doctype"], name=d["name"], case_id=cid, reason="", blocked=False)
                for d in overview.get("related_erp_documents", []) if d.get("name") and d.get("name") != "Pending"]
    wh = overview.get("warehouse_readiness") or {}
    cost = overview.get("cost_summary") or {}
    docs = {d["doctype"]: d["name"] for d in overview.get("related_erp_documents", [])}
    # Keep explicit Case links first; use the existing chain only for navigation.
    order_type = "Purchase Order" if header["trade_type"] == "Import" else "Sales Order"
    order = header.get("purchase_order" if order_type == "Purchase Order" else "sales_order")
    if order:
        from logistics_wizard.workflow import get_workflow_chain_status
        try:
            chain = get_workflow_chain_status(order_type, order).get("steps") or []
        except (frappe.PermissionError, frappe.DoesNotExistError, frappe.ValidationError):
            chain = []
        for step in chain:
            kind, name = step.get("doctype"), step.get("docname")
            if kind == "Purchase Receipt" and name:
                claims = frappe.get_all("Trade Warehouse Receipt", filters={"purchase_receipt": name}, pluck="trade_case")
                if any(owner != cid for owner in claims):
                    continue
            if kind in ("Purchase Receipt", "Stock Entry") and name and kind not in docs:
                doc = frappe.get_doc(kind, name)
                if frappe.has_permission(kind, "read", doc):
                    docs[kind] = name
    actions = []
    def add(key, label, kind="form", doctype=None, name=None, reason="", blocked=False, **extra):
        actions.append(dict(id=key, label=label, kind=kind, doctype=doctype, name=name,
                            case_id=cid, reason=reason, blocked=blocked, **extra))
    if header["trade_type"] == "Import":
        receipt = wh.get("receipt_name")
        shipment = overview.get("shipment_summary") or {}
        wh_done = bool(wh.get("warehouse_ready") or wh.get("discrepancy_resolved"))
        arrival_reason = "Hàng đã đến đích; kiểm tra kế hoạch và tiếp nhận kho." if shipment.get("status") == "Completed" and shipment.get("ata") and not wh_done else ""
        add("warehouse-plan", "Mở phiếu kho" if receipt else "Lập phiếu kho", "form" if receipt else "new",
            "Trade Warehouse Receipt", receipt, reason=arrival_reason, defaults=dict(trade_case=cid, trade_type="Import", shipment_tracking=wh.get("shipment_tracking") or overview.get("shipment_summary", {}).get("shipment_id")))
        add("warehouse-count", "Kiểm đếm", "inspection", "Trade Warehouse Receipt", receipt,
            "Cần lập phiếu kho trước khi kiểm đếm." if not receipt else "", not bool(receipt))
        pr = wh.get("purchase_receipt") or docs.get("Purchase Receipt")
        linked = bool(pr and pr == wh.get("purchase_receipt"))
        add("purchase-receipt", "Mở PR đã liên kết" if linked else ("Tra cứu PR theo PO — chưa liên kết phiếu kho" if pr else "Lập / liên kết PR"), "form", "Purchase Receipt" if pr else "Trade Warehouse Receipt", pr or receipt,
            "PR tìm thấy theo PO chỉ để tra cứu, chưa chứng minh phiếu kho đã nhập hàng." if pr and not linked else ("Cần lập phiếu kho để tạo hoặc liên kết PR đúng Case." if not pr and not receipt else ""), not bool(pr or receipt))
        recovery = wh.get("discrepancy_resolution") or {}
        if wh.get("discrepancy_alert") and wh.get("discrepancy_resolved") and wh.get("stock_receipt_effective"):
            po_closed = (wh.get("po_status") == "Closed") or (recovery.get("po_status") == "Closed")
            rem_qty = wh.get("po_remaining_qty")
            rem_note = " PO đã đóng nghĩa vụ giao phần thiếu; số thiếu vật lý vẫn được giữ nguyên." if po_closed else (f" Còn {rem_qty} {wh.get('stock_uom') or ''} nghĩa vụ PO đang mở." if rem_qty else "")
            finish_label = "Xem kết quả xử lý chênh lệch"
            finish_reason = f"Chênh lệch kiểm đếm đã xử lý và chấp thuận; PR đã xác minh nhập phần đạt.{rem_note}"
            finish_blocked = False
        elif wh.get("discrepancy_alert"):
            finish_label = "Xử lý chênh lệch"
            finish_reason = recovery.get("reason", DISCREPANCY_POLICY)
            finish_blocked = False
        else:
            finish_label = "Hoàn tất nhập kho"
            finish_reason = "Cần PR Submitted đã xác minh có hiệu lực." if not wh.get("stock_receipt_effective") else ("Cần kiểm đếm thực tế và xác nhận hoàn tất trên phiếu kho." if not wh.get("inspection_completed") else "Kiểm đếm và PR Submitted đã được xác minh.")
            finish_blocked = not bool(receipt) or not wh.get("stock_receipt_effective")
        add("warehouse-finish", finish_label, "form" if wh.get("discrepancy_alert") else "inspection", "Trade Warehouse Receipt", receipt,
            finish_reason, finish_blocked, finalize=True)
    sheet = docs.get("Trade Cost Sheet")
    add("cost-sheet", "Mở Cost Sheet" if sheet else "Lập Cost Sheet", "form" if sheet else "new", "Trade Cost Sheet", sheet,
        defaults=dict(trade_case=cid, trade_type=header["trade_type"]))
    add("cost-dashboard", "Mở Dashboard chi phí", "tab", tab="cost")
    if header["trade_type"] == "Import":
        if cost.get("stock_cost_effective") and cost.get("lcv_docstatus") == 1:
            alloc_reason = ""
            alloc_label = "Xem phân bổ LCV đã vốn hóa"
            alloc_blocked = False
        else:
            alloc_reason = "" if sheet and wh.get("warehouse_ready", wh.get("stock_receipt_effective")) else "Cần Cost Sheet và PR Submitted có hiệu lực; kiểm tra chứng từ nguồn trước khi phân bổ."
            alloc_label = "Phân bổ chi phí"
            alloc_blocked = bool(alloc_reason)
        add("cost-allocation", alloc_label, "tab", reason=alloc_reason, blocked=alloc_blocked, tab="cost", focus="allocation")
        lcv = cost.get("lcv_id") or docs.get("Landed Cost Voucher")
        add("landed-cost-voucher", "Mở LCV", "form", "Landed Cost Voucher", lcv,
            "Chưa có LCV; mở Dashboard để kiểm tra và tạo LCV nháp." if not lcv else "", not bool(lcv))
    add("exceptions", "Xem sự cố / giao việc / xác nhận xử lý", "section", section="tc-exceptions-body")
    add("actions", "Theo dõi công việc", "section", section="tc-actions-body")
    return actions
