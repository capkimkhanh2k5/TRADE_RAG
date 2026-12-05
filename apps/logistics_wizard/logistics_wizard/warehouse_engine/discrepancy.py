"""Receipt-level recovery approval; physical counts and native PO obligations stay intact."""
import hashlib
import json
from collections import defaultdict

import frappe
from frappe.utils import flt, now_datetime

from .purchase_receipt import _context, _permission, _validate_pr, _validate_replacement, _post, _fail

PLAN = "Nhập hàng đạt, cách ly hàng hỏng, giữ nghĩa vụ còn thiếu trên PO"
FIELDS = ("resolution_plan", "resolution_reason", "resolution_result", "resolution_evidence",
          "resolution_stock_uom", "resolution_accepted_qty", "resolution_rejected_qty", "resolution_missing_qty",
          "resolution_approved_by", "resolution_approved_at", "resolution_snapshot")
LABELS = {"UNAPPROVED": "Chưa chấp thuận", "APPROVED_PENDING": "Đã chấp thuận, chờ PR có hiệu lực",
          "VERIFIED": "Đã xử lý, chứng từ hợp lệ", "REVERIFY": "Cần xác minh và chấp thuận lại",
          "NOT_APPLICABLE": "Không có chênh lệch"}


def can_approve(receipt, case):
    return (frappe.session.user != "Guest" and "Stock Manager" in frappe.get_roles()
            and frappe.has_permission(receipt.doctype, "write", receipt)
            and frappe.has_permission(case.doctype, "write", case))


def validate_approval_fields(doc, old):
    changed = any(doc.get(key) != (old.get(key) if old else None) for key in FIELDS
                  if doc.get(key) or (old and old.get(key)))
    if changed and getattr(frappe.flags, "m5_approving_receipt", None) != doc.name:
        _fail("Dùng thao tác Chấp thuận phương án; không sửa trực tiếp bằng chứng và kết quả phê duyệt.")


def required_actions(receipt):
    from logistics_wizard.exception_engine.operations import rows, access, WAREHOUSE_ACTION_TITLES
    approved_ids = {a["shipment_exception"] for a in json.loads(receipt.get("resolution_snapshot") or "{}").get("actions", [])}
    candidates = frappe.get_all("Shipment Exception", filters={"trade_case": receipt.trade_case,
        "exception_type": "Warehouse Discrepancy", "reference_doctype": receipt.doctype,
        "reference_name": receipt.name}, fields=["name", "status"])
    # A later explicit Close does not erase a valid approval; unrelated legacy Closed records cannot supply one.
    incidents = [e.name for e in candidates if e.status != "Closed" or e.name in approved_ids]
    if len(incidents) != 1:
        _fail("Cần một sự cố chênh lệch liên kết đúng phiếu kho; không mở lại sự cố legacy đã Closed.")
    access(frappe.get_doc("Shipment Exception", incidents[0]))
    actions = [a for a in rows("Trade Action Item", receipt.trade_case) if a.shipment_exception == incidents[0]]
    selected = []
    for title in WAREHOUSE_ACTION_TITLES:
        matches = [a for a in actions if a.action_title == title and a.status == "Completed"]
        if len(matches) != 1:
            _fail("Chưa hoàn thành công việc bắt buộc: " + title)
        a = matches[0]
        if not a.owner_user or not a.due_date or not str(a.notes or "").strip():
            _fail("Công việc phải có người thực hiện, hạn và kết quả xử lý: " + title)
        selected.append({key: a.get(key) for key in
                         ("name", "shipment_exception", "owner_user", "due_date", "status", "notes", "completed_at")})
    return selected


def validate_quantities(receipt, po, pr, stock_uom):
    if len(po.items) != 1 or len(pr.items) != 1:
        _fail("Chỉ xử lý tự động một PO Item / một PR Item. Nhiều mặt hàng cần bằng chứng kiểm đếm chi tiết từng dòng; không tự chia số lượng.")
    source, row = po.items[0], pr.items[0]
    precision = max(receipt.precision("expected_qty"), receipt.precision("received_qty"))
    same = lambda a, b: flt(a, precision) == flt(b, precision)
    expected, received, damaged = (flt(receipt.get(k)) for k in ("expected_qty", "received_qty", "damaged_qty"))
    if not stock_uom or stock_uom != source.stock_uom or stock_uom != row.stock_uom:
        _fail("Phải xác nhận đúng Stock UOM của số kiểm đếm và PO/PR.")
    if not receipt.get("inspected_at") or not receipt.get("container_seal_intact"):
        _fail("Thiếu biên bản kiểm đếm hoặc niêm phong bất thường: cần phương án giám định riêng.")
    if received > expected or received <= damaged or damaged < 0 or not same(source.stock_qty, expected):
        _fail("Số liệu chưa phù hợp phương án nhận thiếu/cách ly hỏng; cần đối soát chi tiết trước khi chấp thuận.")
    accepted, missing = received - damaged, expected - received
    factor = flt(row.conversion_factor)
    if row.purchase_order_item != source.name or row.item_code != source.item_code or factor <= 0:
        _fail("PR phải dùng đúng dòng PO và hệ số quy đổi thực tế.")
    if not all((same(row.qty * factor, accepted), same(row.stock_qty, accepted),
                same(row.received_qty * factor, received), same(row.rejected_qty * factor, damaged),
                same(row.received_stock_qty, received), same(receipt.missing_qty, missing))):
        _fail("PR phải khớp kiểm đếm: hàng đạt = thực nhận - hỏng; hỏng vào kho từ chối; hàng thiếu không được nhập.")
    if not row.warehouse or (damaged and (not row.rejected_warehouse or row.rejected_warehouse == row.warehouse)):
        _fail("Cần kho hàng đạt và kho hàng bị từ chối riêng cho số hàng hỏng.")
    for name in {row.warehouse, row.rejected_warehouse} - {None, ""}:
        wh = frappe.get_doc("Warehouse", name)
        _permission(wh, "read")
        if wh.company != po.company or wh.is_group or wh.disabled:
            _fail("Kho phải đang hoạt động, không phải nhóm và thuộc cùng công ty.")
    return dict(expected=expected, received=received, missing=missing, damaged=damaged,
                accepted=accepted, stock_uom=stock_uom)


def basis(receipt, po, pr):
    quantities = validate_quantities(receipt, po, pr, receipt.resolution_stock_uom)
    evidence = frappe.get_doc("File", receipt.resolution_evidence)
    _permission(evidence, "read")
    if evidence.attached_to_doctype != receipt.doctype or evidence.attached_to_name != receipt.name:
        _fail("Bằng chứng phải là tệp đính kèm đúng phiếu kho này.")
    content = evidence.get_content()
    if not content:
        _fail("Tệp bằng chứng trống.")
    if isinstance(content, str): content = content.encode("utf-8")
    if receipt.resolution_plan != PLAN or not str(receipt.resolution_reason or "").strip() or not str(receipt.resolution_result or "").strip():
        _fail("Cần phương án, lý do và kết quả xử lý cụ thể; không tự chấp thuận phương án tài chính khác.")
    if po.docstatus != 1 or pr.docstatus == 2 or pr.is_return:
        _fail("PO/PR đã hủy hoặc PR trả hàng; cần xác minh lại phương án.")
    returns = frappe.get_all("Purchase Receipt", filters={"return_against": pr.name, "docstatus": 1}, pluck="name")
    return dict(receipt={k: receipt.get(k) for k in ("name", "trade_case", "shipment_tracking", "expected_qty",
                    "received_qty", "missing_qty", "damaged_qty", "container_seal_intact", "inspected_by", "inspected_at")},
                quantities=quantities, plan=receipt.resolution_plan, reason=receipt.resolution_reason, result=receipt.resolution_result,
                evidence=dict(name=evidence.name, sha256=hashlib.sha256(content).hexdigest()),
                actions=required_actions(receipt),
                po=dict(name=po.name, company=po.company, supplier=po.supplier,
                        items=[{k: r.get(k) for k in ("name", "item_code", "qty", "stock_qty", "stock_uom", "conversion_factor")} for r in po.items]),
                pr=dict(name=pr.name, company=pr.company, supplier=pr.supplier, currency=pr.currency,
                        items=[{k:r.get(k) for k in ("name", "purchase_order", "purchase_order_item", "item_code", "qty",
                            "received_qty", "rejected_qty", "stock_qty", "received_stock_qty", "stock_uom", "uom",
                            "conversion_factor", "warehouse", "rejected_warehouse", "rate")} for r in pr.items]), returns=returns)


def encoded(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)


def validate_approved_pr(receipt, po, pr):
    # Browser JSON uses 975 where ORM uses 975.0; compare values, not number formatting.
    if receipt.get("resolution_snapshot") and json.loads(encoded(basis(receipt, po, pr))) != json.loads(receipt.resolution_snapshot):
        _fail("Kiểm đếm, phương án hoặc chứng từ căn cứ đã thay đổi; cần xác minh và chấp thuận lại.")


def verified_ledger(pr, quantities):
    if not frappe.has_permission("Stock Ledger Entry", "read"):
        _fail("Không đủ quyền xác minh Stock Ledger Entry của PR.")
    row = pr.items[0]
    ledger = frappe.get_all("Stock Ledger Entry", filters={"voucher_type":"Purchase Receipt", "voucher_no":pr.name,
        "voucher_detail_no":row.name, "is_cancelled":0}, fields=["warehouse", "actual_qty"])
    totals = defaultdict(float)
    for entry in ledger: totals[entry.warehouse] += flt(entry.actual_qty)
    precision = row.precision("stock_qty")
    wanted = {row.warehouse:quantities["accepted"]}
    if quantities["damaged"]:wanted[row.rejected_warehouse] = quantities["damaged"]
    if {k:flt(v,precision) for k,v in totals.items() if flt(v,precision)} != {k:flt(v,precision) for k,v in wanted.items()}:
        _fail("Sổ kho chưa khớp PR: phải có đúng hàng đạt và hàng hỏng ở hai kho; không nhập phần thiếu.")


def status(receipt):
    result = dict(state="UNAPPROVED", verified=False, reason="Cần hoàn tất hai công việc, biên bản và chấp thuận phương án xử lý.")
    message_count = len(getattr(frappe.local, 'message_log', None) or [])
    if not receipt.get("discrepancy_alert"):
        return dict(state="NOT_APPLICABLE", verified=False, reason="")
    try:
        wh, case, po = _context(receipt["name"] if isinstance(receipt, dict) else receipt.name)
        result["can_approve"] = bool(can_approve(wh, case) and case.status not in ("Closed", "Completed", "Cancelled"))
        result["approved_by"] = wh.resolution_approved_by
        result["approved_at"] = str(wh.resolution_approved_at or "")
        result["plan"] = wh.resolution_plan
        # Native ERPNext PO received_qty counts accepted + rejected received quantities.
        if len(po.items) == 1:
            item = po.items[0]
            result["stock_uom"] = item.stock_uom
            result["po_unreceived_qty"] = max(flt(item.qty)-flt(item.received_qty), 0) * flt(item.conversion_factor or 1)
            result["po_remaining_qty"] = 0.0 if po.status == "Closed" else result["po_unreceived_qty"]
            result["po_status"] = po.status
        if not wh.get("resolution_snapshot"):
            required_actions(wh)
            missing_parts = []
            pr_valid = False
            if not wh.get("purchase_receipt"):
                missing_parts.append("tạo hoặc liên kết PR")
            else:
                try:
                    pr_doc = frappe.get_doc("Purchase Receipt", wh.purchase_receipt)
                    _permission(pr_doc, "read")
                    validate_quantities(wh, po, pr_doc, wh.resolution_stock_uom or result.get("stock_uom"))
                    pr_valid = True
                except Exception:
                    missing_parts.append("cập nhật PR đúng số đạt/hỏng")
            has_evidence = bool(
                wh.get("resolution_evidence")
                or frappe.db.exists("File", {"attached_to_doctype": wh.doctype, "attached_to_name": wh.name})
            )
            if not has_evidence:
                missing_parts.append("đính kèm biên bản kiểm đếm")
            missing_parts.append("Stock Manager bấm Chấp thuận phương án")
            result["reason"] = "Hai công việc đã hoàn tất; cần " + ", ".join(missing_parts) + "."
            return result
        result["state"] = "REVERIFY"
        pr = frappe.get_doc("Purchase Receipt", wh.purchase_receipt)
        _permission(pr, "read")
        _validate_pr(wh, case, po, pr)
        current = basis(wh, po, pr)
        if json.loads(encoded(current)) != json.loads(wh.resolution_snapshot):
            _fail("Căn cứ chấp thuận đã thay đổi; cần chấp thuận lại.")
        if pr.docstatus != 1:
            result.update(state="APPROVED_PENDING", reason="Đã chấp thuận phương án. Người có quyền cần kiểm tra và Submit PR trên biểu mẫu ERPNext chuẩn.")
        else:
            verified_ledger(pr, current["quantities"])
            po_note = "PO đã đóng; không còn nghĩa vụ giao bổ sung." if po.status == "Closed" else "PO còn thiếu tiếp tục được theo dõi, không tự đóng PO."
            result.update(state="VERIFIED", verified=True, exception_name=current["actions"][0]["shipment_exception"], reason="PR Submitted và sổ kho khớp phương án. Giữ nguyên chênh lệch vật lý; " + po_note)
    except Exception as exc:
        # Lỗi xác minh đã được trả trong reason; không bật thêm hộp thoại lỗi
        # cho mỗi lần đọc trạng thái/AI. Không thay đổi validation khi ghi.
        frappe.local.message_log = (getattr(frappe.local, 'message_log', None) or [])[:message_count]
        result["reason"] = str(exc) if isinstance(exc, (frappe.ValidationError, frappe.PermissionError)) else "Không xác minh được bằng chứng xử lý; kiểm tra quyền và chứng từ."
    finally:
        result["label"] = LABELS[result["state"]]
    return result


@_post
def approve_discrepancy(receipt_name, purchase_receipt, stock_uom, reason, result_notes, evidence):
    receipt, case, po = _context(receipt_name, write=True, lock=True)
    _permission(case, "write")
    if not can_approve(receipt, case):
        raise frappe.PermissionError("Cần quyền Stock Manager và quyền cập nhật phiếu kho/hồ sơ.")
    if case.status in ("Closed", "Completed", "Cancelled"):
        _fail("Không thay đổi hồ sơ đã đóng/hủy.")
    if not receipt.discrepancy_alert:
        _fail("Phiếu không có chênh lệch cần chấp thuận.")
    required_actions(receipt)
    if not all(str(x or "").strip() for x in (reason, result_notes, evidence, stock_uom, purchase_receipt)):
        _fail("Phải có PR, Stock UOM, lý do, kết quả xử lý và tệp bằng chứng.")
    pr = frappe.get_doc("Purchase Receipt", purchase_receipt, for_update=True)
    _permission(pr, "read")
    _validate_pr(receipt, case, po, pr, lock=True, check_resolution=False)
    _validate_replacement(receipt, case, po, pr)
    receipt.purchase_receipt = pr.name
    receipt.resolution_plan = PLAN
    receipt.resolution_stock_uom = stock_uom
    receipt.resolution_reason = reason
    receipt.resolution_result = result_notes
    receipt.resolution_evidence = evidence
    receipt.resolution_snapshot = encoded(basis(receipt, po, pr))
    quantities = json.loads(receipt.resolution_snapshot)["quantities"]
    receipt.resolution_accepted_qty = quantities["accepted"]
    receipt.resolution_rejected_qty = quantities["damaged"]
    receipt.resolution_missing_qty = quantities["missing"]
    receipt.resolution_approved_by = frappe.session.user
    receipt.resolution_approved_at = now_datetime()
    previous = getattr(frappe.flags, "m5_approving_receipt", None)
    frappe.flags.m5_approving_receipt = receipt.name
    try:receipt.save()
    finally:frappe.flags.m5_approving_receipt = previous
    receipt.add_comment("Comment", "Chấp thuận phương án bởi "+frappe.session.user+": "+reason+"; "+result_notes+
                        ". Hàng đạt/hỏng/thiếu: "+str(quantities["accepted"])+"/"+str(quantities["damaged"])+"/"+str(quantities["missing"])+". Không kết thúc nghĩa vụ PO.")
    return dict(success=True, purchase_receipt=pr.name, recovery=status(receipt))
