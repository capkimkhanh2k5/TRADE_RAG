"""Proposed conservative close policy for leader review; never closes or waives a PO."""
from math import isfinite

import frappe
from frappe.utils import flt
from .purchase_receipt import _permission, _validate_pr

POLICY = "Đề xuất bảo thủ cần leader review: chấp thuận chênh lệch không kết thúc nghĩa vụ nhận hàng. Scope riêng chỉ nhận khi PO gắn một Case, hoặc kế hoạch kho cùng một PO Item/đơn vị phân chia đủ PO; không rõ scope thì UNVERIFIED. PO Closed native chỉ kết thúc phần nghĩa vụ đã xác định, không tự đóng PO."


def receiving_obligation(case, lock=False):
    def answer(state, reason, **evidence):
        return dict(status=state, reason=reason, policy_review=POLICY, **evidence)
    try:
        if case.trade_type != "Import":
            return answer("NOT_APPLICABLE", "Không áp dụng nghĩa vụ nhận hàng nhập khẩu.")
        if not case.purchase_order:
            return answer("UNVERIFIED", "Chưa có PO để xác định nghĩa vụ nhận hàng của Case.")
        po = frappe.get_doc("Purchase Order", case.purchase_order, for_update=lock)
        _permission(po, "read")
        if po.docstatus != 1 or po.company != case.company or not po.items:
            return answer("UNVERIFIED", "PO chưa có hiệu lực hoặc chưa xác định được dòng hàng/công ty.")
        related = frappe.db.get_values("Trade Case", {"purchase_order":po.name}, ["name"], pluck=True, for_update=lock)
        if case.name not in related:
            return answer("UNVERIFIED", "Liên kết Case/PO đã thay đổi; cần xác minh lại.")
        original = {r.name:r for r in po.items}
        scope = {key:flt(row.stock_qty) for key,row in original.items()}
        own_receipts = []
        if len(related) == 1:
            scope_kind = "EXCLUSIVE_PO"
            names = frappe.get_all("Trade Warehouse Receipt", filters={"trade_case":case.name}, pluck="name")
            own_receipts = [frappe.get_doc("Trade Warehouse Receipt", n, for_update=lock) for n in sorted(names)]
        else:
            # An aggregate count cannot allocate multiple items or mix order/stock units.
            if len(po.items) != 1 or po.items[0].uom != po.items[0].stock_uom or flt(po.items[0].conversion_factor) != 1:
                return answer("UNVERIFIED", "PO dùng chung: thiếu phạm vi số lượng theo từng PO Item và đơn vị của mỗi Case.")
            row = po.items[0]; assigned = {}; total = 0
            for name in sorted(related):
                peer = frappe.get_doc("Trade Case", name)
                _permission(peer, "read")
                if peer.company != po.company or peer.trade_type != "Import":
                    return answer("UNVERIFIED", "PO dùng chung có Case không khớp công ty/loại hình.")
                names = frappe.get_all("Trade Warehouse Receipt", filters={"trade_case":name}, pluck="name")
                receipts = [frappe.get_doc("Trade Warehouse Receipt", n, for_update=lock) for n in sorted(names)]
                if not receipts:
                    return answer("UNVERIFIED", "PO dùng chung: chưa có kế hoạch kho xác định phần nghĩa vụ của từng Case.")
                amount = 0
                for receipt in receipts:
                    _permission(receipt, "read")
                    quantity = flt(receipt.expected_qty)
                    if not isfinite(quantity) or quantity <= 0 or receipt.trade_type != "Import" or (receipt.resolution_stock_uom and receipt.resolution_stock_uom != row.stock_uom):
                        return answer("UNVERIFIED", "Kế hoạch kho chưa xác định số lượng/đơn vị hợp lệ cho scope Case.")
                    amount += quantity
                assigned[name] = amount; total += amount
                if name == case.name: own_receipts = receipts
            if flt(total,row.precision("stock_qty")) != flt(row.stock_qty,row.precision("stock_qty")):
                return answer("UNVERIFIED", "Tổng phạm vi các Case chưa khớp PO; không tự gán phần còn thiếu cho Case hiện tại.")
            scope = {row.name:assigned[case.name]}; scope_kind = "PARTITIONED_RECEIVING_PLANS"
        received = {key:0.0 for key in original}; sources = []; seen = set()
        for receipt in own_receipts:
            _permission(receipt, "read")
            if not receipt.purchase_receipt or receipt.purchase_receipt in seen: continue
            seen.add(receipt.purchase_receipt)
            pr = frappe.get_doc("Purchase Receipt", receipt.purchase_receipt, for_update=lock)
            _permission(pr, "read")
            _validate_pr(receipt, case, po, pr, allow_cancelled=True, check_resolution=False)
            if pr.docstatus != 1: continue
            documents = [pr]
            for name in sorted(frappe.get_all("Purchase Receipt", filters={"return_against":pr.name,"docstatus":1}, pluck="name")):
                returned = frappe.get_doc("Purchase Receipt", name, for_update=lock)
                _permission(returned, "read")
                if not returned.is_return or returned.company != po.company:
                    return answer("UNVERIFIED", "Chưa xác minh được chứng từ trả hàng trong phạm vi PR.")
                documents.append(returned)
            for source in documents:
                sources.append(source.name)
                for row in source.items:
                    key = row.purchase_order_item
                    if row.purchase_order != po.name or key not in original or row.stock_uom != original[key].stock_uom:
                        return answer("UNVERIFIED", "PR/return chưa khớp PO Item và đơn vị trong scope.")
                    quantity = flt(row.received_stock_qty)
                    if not isfinite(quantity):return answer("UNVERIFIED", "Số thực nhận PR không hợp lệ.")
                    received[key] += quantity
        items = []
        for key,expected in scope.items():
            row = original[key]; precision = row.precision("stock_qty"); actual = flt(received[key],precision)
            if not isfinite(expected) or expected < 0 or actual < 0 or actual > flt(expected,precision):
                return answer("UNVERIFIED", "Số nhận của Case vượt/không khớp phạm vi; cần đối soát, không tự phân bổ lại.")
            items.append(dict(po_item=key,item_code=row.item_code,stock_uom=row.stock_uom,
                expected_qty=expected,received_qty=actual,remaining_qty=flt(max(expected-actual,0),precision)))
        evidence = dict(po=po.name,po_status=po.status,scope=scope_kind,items=items,receipts=sources)
        missing = [r for r in items if r["remaining_qty"] > 0]
        if not missing:return answer("PASS", "Đã nhận đủ phần nghĩa vụ thuộc Case theo PR có hiệu lực.", **evidence)
        if po.status == "Closed":
            return answer("PASS", "Phạm vi Case đã rõ; PO Closed native là căn cứ kết thúc phần nghĩa vụ còn lại. Không coi chấp thuận chênh lệch là miễn nghĩa vụ.", closure_basis="NATIVE_PO_CLOSED", **evidence)
        message = "; ".join(str(r["remaining_qty"])+" "+r["stock_uom"]+" ("+r["item_code"]+")" for r in missing)
        return answer("FAIL", "Còn nghĩa vụ nhận hàng thuộc Case: "+message+". Chưa có căn cứ kết thúc hợp lệ; phương án kho đang giữ nghĩa vụ PO.", **evidence)
    except (frappe.PermissionError,frappe.DoesNotExistError,frappe.ValidationError):
        return answer("UNVERIFIED", "Chưa đủ quyền/bằng chứng xác định nghĩa vụ nhận hàng riêng của Case.")
