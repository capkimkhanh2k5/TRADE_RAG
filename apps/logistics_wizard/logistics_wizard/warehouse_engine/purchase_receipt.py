"""Controlled M5 integration. No implicit receipt creation or aggregate allocation.

Mutations belong to the caller's Frappe POST transaction; never commit here.
The existing single PR Link represents one receipt, not a cumulative PO balance.
"""
from decimal import Decimal
from functools import wraps

try:
    import frappe
except ImportError:
    frappe = None


def _post(fn):
    @wraps(fn)
    def action(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            conflicts = tuple(cls for name in ("QueryDeadlockError", "QueryTimeoutError", "TimestampMismatchError")
                              if isinstance(cls := getattr(frappe, name, None), type))
            if conflicts and isinstance(exc, conflicts):
                # Do not restart/commit a caller's transaction here. Raising
                # preserves Frappe's whole-request rollback; a fresh request
                # can then reuse the PR created by the winning transaction.
                _fail("Warehouse record changed concurrently; refresh verification and retry the operation.")
            raise
    return frappe.whitelist(methods=["POST"])(action) if frappe else action


def _fail(message):
    if frappe:
        frappe.throw(message)
    raise ValueError(message)


def _authenticated():
    if not frappe or not getattr(frappe, "db", None):
        _fail("Frappe database is required; no mock Purchase Receipt will be created.")
    if not getattr(getattr(frappe, "session", None), "user", None) or frappe.session.user == "Guest":
        _deny("An authenticated user is required for Purchase Receipt operations.")


def _deny(message):
    raise getattr(frappe, "PermissionError", PermissionError)(message)


def _permission(doc, ptype):
    # Document.check_permission honours flags.ignore_permissions. This explicit
    # check also protects links assigned through the legacy inspection endpoint.
    if not frappe.has_permission(doc.doctype, ptype=ptype, doc=doc):
        _deny(f"Permission denied: {doc.doctype} ({ptype}).")


def _context(receipt_name, *, write=False, lock=False):
    _authenticated()
    receipt = frappe.get_doc("Trade Warehouse Receipt", receipt_name, for_update=lock)
    _permission(receipt, "write" if write else "read")
    case = frappe.get_doc("Trade Case", receipt.trade_case, for_update=lock)
    _permission(case, "read")
    if case.get("trade_type") != "Import" or receipt.get("trade_type") != "Import":
        _fail("Purchase Receipt integration requires an Import Case and Import warehouse receipt.")
    if not case.get("purchase_order"):
        _fail("Trade Case has no Purchase Order.")
    # All controlled create/link operations for the PO serialize on this row,
    # including requests for different warehouse receipts sharing that PO.
    po = frappe.get_doc("Purchase Order", case.purchase_order, for_update=lock)
    _permission(po, "read")
    if po.docstatus != 1:
        _fail("Trade Case must reference a Submitted Purchase Order.")
    if not case.get("company") or case.company != po.company:
        _fail("Trade Case and Purchase Order must have the same explicit Company.")
    if case.get("supplier") and case.supplier != po.supplier:
        _fail("Trade Case Supplier does not match Purchase Order.")
    return receipt, case, po


def _claims(pr_name, *, lock=False):
    if lock:
        return frappe.db.get_values("Trade Warehouse Receipt", {"purchase_receipt": pr_name},
                                    ["name", "trade_case"], as_dict=True, for_update=True)
    return frappe.get_all("Trade Warehouse Receipt", filters={"purchase_receipt": pr_name},
                          fields=["name", "trade_case"])


def _validate_pr(receipt, case, po, pr, *, allow_cancelled=False, lock=False, check_resolution=True):
    if pr.get("company") != po.company or pr.get("supplier") != po.supplier:
        _fail("Purchase Receipt Company/Supplier does not match this case's Purchase Order.")
    if pr.get("is_return") or pr.docstatus not in ((0, 1, 2) if allow_cancelled else (0, 1)):
        _fail("Only a non-return Draft or Submitted Purchase Receipt can be linked.")
    po_items = {r.name: r for r in po.items}
    if not pr.items:
        _fail("Purchase Receipt has no items.")
    for row in pr.items:
        original = po_items.get(row.get("purchase_order_item"))
        if row.get("purchase_order") != po.name or not original or row.item_code != original.item_code:
            _fail("Every PR row must reference an item of this case's single Purchase Order.")
    # Inspect the whole amendment lineage: a new PR name must not allow another
    # case to take ownership of a receipt whose cancelled ancestor is claimed.
    ancestor = pr
    seen = set()
    while ancestor:
        if ancestor.name:
            if ancestor.name in seen:
                _fail("Invalid circular Purchase Receipt amendment chain.")
            seen.add(ancestor.name)
            claims = _claims(ancestor.name, lock=lock)
            if any(row["name"] != receipt.name for row in claims):
                _fail("Purchase Receipt/amendment is already linked to another warehouse receipt/case.")
        previous = ancestor.get("amended_from")
        if not previous:
            break
        ancestor = frappe.get_doc("Purchase Receipt", previous, for_update=lock)
        _permission(ancestor, "read")
        if ancestor.docstatus != 2 or ancestor.company != po.company or ancestor.supplier != po.supplier:
            _fail("Amendment must descend from a Cancelled PR for this Company/Supplier.")
        if not ancestor.items or any(row.get("purchase_order") != po.name for row in ancestor.items):
            _fail("Amendment ancestor does not belong to this Purchase Order.")

    if check_resolution and receipt.get("discrepancy_alert") and receipt.get("resolution_snapshot"):
        from .discrepancy import validate_approved_pr
        validate_approved_pr(receipt, po, pr)


def _validate_replacement(receipt, case, po, pr):
    old_name = receipt.get("purchase_receipt")
    if not old_name or old_name == pr.name:
        return
    old = frappe.get_doc("Purchase Receipt", old_name)
    _permission(old, "read")
    _validate_pr(receipt, case, po, old, allow_cancelled=True, lock=True, check_resolution=False)
    if old.docstatus != 2 or pr.get("amended_from") != old_name:
        _fail("Single PR Link cannot be overwritten. Link only a direct amendment of the cancelled PR; "
              "additional partial receipts need separate warehouse records/schema review.")


def _result(pr, *, reused):
    return {"success": True, "purchase_receipt": pr.name, "docstatus": pr.docstatus,
            "stock_receipt_effective": pr.docstatus == 1, "reused": reused}


def _map_purchase_order(po_name):
    from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt
    return make_purchase_receipt(po_name)


@_post
def create_purchase_receipt_draft(receipt_name: str, rejected_warehouse=None):
    """Map outstanding PO items, apply single-item inspection quantities when unambiguous, and link Draft."""
    receipt, case, po = _context(receipt_name, write=True, lock=True)
    if receipt.get("purchase_receipt"):
        pr = frappe.get_doc("Purchase Receipt", receipt.purchase_receipt, for_update=True)
        _permission(pr, "read")
        _validate_pr(receipt, case, po, pr, lock=True)
        return _result(pr, reused=True)
    if not frappe.has_permission("Purchase Receipt", ptype="create"):
        _deny("Permission denied: Purchase Receipt (create).")
    if po.docstatus != 1 or po.get("status") in ("Closed", "On Hold", "Cancelled"):
        _fail("Purchase Order must be Submitted and open for receipt.")
    if float(po.get("per_received") or 0) >= 100:
        _fail("Purchase Order has no outstanding receipt quantity.")

    # Never infer ownership of an existing ERPNext PR from PO alone, even when
    # only one candidate exists. An explicit link request records that choice.
    parents = set(frappe.db.get_values("Purchase Receipt Item",
        {"purchase_order": po.name, "docstatus": ["in", [0, 1]]}, "parent", pluck=True, for_update=True))
    candidates = []
    for name in sorted(parents):
        candidate = frappe.get_doc("Purchase Receipt", name)
        _permission(candidate, "read")
        candidates.append(name)
    if candidates:
        return {"success": False, "selection_required": True, "candidates": candidates,
                "error": "Existing PRs reference this PO; explicitly select/link a valid PR or review partial receipts."}

    pr = _map_purchase_order(po.name)
    if pr.docstatus != 0:
        _fail("ERPNext mapper must return a Draft.")
    auto_filled = False
    if len(po.items) == 1 and len(pr.items) == 1 and receipt.get("received_qty") is not None:
        row, po_row = pr.items[0], po.items[0]
        factor = float(row.get("conversion_factor") or po_row.get("conversion_factor") or 1)
        received = float(receipt.get("received_qty") or 0)
        damaged = float(receipt.get("damaged_qty") or 0)
        accepted = max(received - damaged, 0.0)
        if factor > 0 and received > 0 and damaged >= 0 and row.get("stock_uom") == po_row.get("stock_uom"):
            acc_qty = round(accepted / factor, 6)
            rej_qty = round(damaged / factor, 6)
            rec_qty = round(received / factor, 6)
            if rec_qty <= float(row.get("qty") or po_row.get("qty") or 0) + 1e-6:
                if receipt.get("warehouse"):
                    wh_doc = frappe.get_doc("Warehouse", receipt.warehouse)
                    _permission(wh_doc, "read")
                    if wh_doc.company == po.company and not wh_doc.is_group and not wh_doc.disabled:
                        row.warehouse = wh_doc.name
                if rej_qty > 0:
                    chosen_rej = (rejected_warehouse or "").strip() if rejected_warehouse else ""
                    if not chosen_rej:
                        comp_scrap = frappe.get_cached_value("Company", po.company, "default_scrap_warehouse")
                        if comp_scrap and not str(comp_scrap).startswith("QA-"):
                            chosen_rej = comp_scrap
                    if chosen_rej:
                        rej_doc = frappe.get_doc("Warehouse", chosen_rej)
                        _permission(rej_doc, "read")
                        if rej_doc.company != po.company or rej_doc.is_group or rej_doc.disabled or rej_doc.name == row.warehouse:
                            _fail("Kho hàng hỏng / cách ly phải đang hoạt động, cùng công ty và khác kho hàng đạt.")
                        row.rejected_warehouse = rej_doc.name
                    else:
                        return {
                            "success": False,
                            "rejected_warehouse_required": True,
                            "accepted_qty": acc_qty,
                            "rejected_qty": rej_qty,
                            "received_qty": rec_qty,
                            "warehouse": row.warehouse,
                            "error": "Kiểm đếm có hàng hỏng: hãy chọn Kho hàng hỏng / cách ly hợp lệ (hoặc cấu hình trên Công ty) để điền PR nháp.",
                        }
                row.qty = acc_qty
                row.rejected_qty = rej_qty
                row.received_qty = rec_qty
                auto_filled = True
    _validate_pr(receipt, case, po, pr, lock=True)
    pr.insert()  # Normal ERPNext permissions, warehouse, UOM and QI validation.
    receipt.purchase_receipt = pr.name
    receipt.save()
    return {**_result(pr, reused=False), "auto_filled": auto_filled}


@_post
def link_purchase_receipt(receipt_name: str, purchase_receipt: str):
    """User-selected existing PR; no backfill, submit or implicit replacement."""
    receipt, case, po = _context(receipt_name, write=True, lock=True)
    pr = frappe.get_doc("Purchase Receipt", purchase_receipt, for_update=True)
    _permission(pr, "read")
    _validate_pr(receipt, case, po, pr, lock=True)
    _validate_replacement(receipt, case, po, pr)
    reused = receipt.get("purchase_receipt") == pr.name
    if not reused:
        receipt.purchase_receipt = pr.name
        receipt.save()
    return _result(pr, reused=reused)


def validate_receipt_link(receipt):
    """Controller guard for direct saves and legacy API Link assignment."""
    old = receipt.get_doc_before_save()
    if old and old.get("purchase_receipt") and old.get("trade_case") != receipt.get("trade_case"):
        _fail("A warehouse receipt with a PR audit link cannot be transferred to another case.")
    relevant = ("purchase_receipt", "trade_case", "trade_type")
    if old and all(old.get(key) == receipt.get(key) for key in relevant):
        return
    if not receipt.get("purchase_receipt"):
        if old and old.get("purchase_receipt"):
            _fail("Do not clear the PR audit link; cancelled PRs remain linked until explicit amendment.")
        return
    _authenticated()
    _permission(receipt, "create" if receipt.is_new() else "write")
    case = frappe.get_doc("Trade Case", receipt.trade_case, for_update=True)
    _permission(case, "read")
    if case.get("trade_type") != "Import" or receipt.get("trade_type") != "Import":
        _fail("Purchase Receipt requires an Import warehouse receipt/case.")
    if not case.get("purchase_order"):
        _fail("Trade Case has no Purchase Order.")
    po = frappe.get_doc("Purchase Order", case.purchase_order, for_update=True)
    _permission(po, "read")
    if po.docstatus != 1 or not case.get("company") or case.company != po.company:
        _fail("Trade Case Company does not match Purchase Order.")
    if case.get("supplier") and case.supplier != po.supplier:
        _fail("Trade Case Supplier does not match Purchase Order.")
    pr = frappe.get_doc("Purchase Receipt", receipt.purchase_receipt, for_update=True)
    _permission(pr, "read")
    _validate_pr(receipt, case, po, pr, lock=True)
    if old:
        _validate_replacement(old, case, po, pr)


def case_purchase_receipts(case_id, warehouse):
    """PR found through the PO is evidence for lookup, not a warehouse Link."""
    case = frappe.get_doc("Trade Case", case_id)
    _permission(case, "read")
    names = set()
    if case.get("purchase_order"):
        names.update(frappe.get_all("Purchase Receipt Item", filters={"purchase_order": case.purchase_order}, pluck="parent"))
    if warehouse.get("purchase_receipt"):
        names.add(warehouse["purchase_receipt"])
    result = []
    for name in sorted(names):
        pr = frappe.get_doc("Purchase Receipt", name)
        if not frappe.has_permission(pr.doctype, "read", pr):
            continue
        linked = name == warehouse.get("purchase_receipt")
        valid = bool(pr.docstatus != 2 and not pr.is_return and pr.company == case.company
                     and pr.supplier == case.supplier and pr.items
                     and all(r.purchase_order == case.purchase_order for r in pr.items)
                     and not any(c["trade_case"] != case_id for c in _claims(name)))
        effective = bool(linked and valid and warehouse.get("stock_receipt_effective"))
        status = {0: "Nháp — chưa có hiệu lực", 1: "Đã duyệt — chưa xác minh hiệu lực trên phiếu kho", 2: "Đã hủy — không còn hiệu lực"}[pr.docstatus]
        if effective:
            status = "Đã duyệt — đã xác minh có hiệu lực"
        elif not valid and pr.docstatus != 2:
            status = "Không hợp lệ cho phiếu kho / cần xác minh"
        relation = "Đã liên kết phiếu kho" if linked else "Tìm thấy theo PO của Case — chưa liên kết phiếu kho"
        result.append(dict(name=name, docstatus=pr.docstatus, linked_to_warehouse=linked,
                           valid_for_case=valid, stock_receipt_effective=effective, status=status,
                           label=relation + "; " + status))
    return result


def get_purchase_receipt_verification(receipt):
    """Live evidence, independent of inspection status; never writes or commits."""
    result = {"purchase_receipt_docstatus": None, "stock_receipt_effective": False,
              "purchase_receipt_verification": "NOT_LINKED"}
    if not receipt.get("purchase_receipt"):
        return result
    try:
        wh, case, po = _context(receipt["name"])
        pr = frappe.get_doc("Purchase Receipt", wh.purchase_receipt)
        _permission(pr, "read")
        _validate_pr(wh, case, po, pr, allow_cancelled=True)
        result.update(purchase_receipt_docstatus=pr.docstatus,
                      stock_receipt_effective=pr.docstatus == 1,
                      purchase_receipt_verification={0: "DRAFT", 1: "VERIFIED_SUBMITTED", 2: "CANCELLED"}[pr.docstatus])
    except Exception:
        # Fail closed, without exposing permission-sensitive ERP document details.
        result["purchase_receipt_verification"] = "UNVERIFIED"
    return result


def on_purchase_receipt_submit(doc, method=None):
    """Validate only explicit Links. Never choose the first case for a PO."""
    claims = frappe.get_all("Trade Warehouse Receipt", filters={"purchase_receipt": doc.name},
                            fields=["name", "trade_case"])
    if len(claims) > 1:
        _fail("Purchase Receipt is ambiguously linked to multiple warehouse receipts.")
    notify_cases = set()
    for claim in claims:
        receipt, case, po = _context(claim["name"])
        if doc.docstatus != 1:
            _fail("Submit callback requires a Submitted Purchase Receipt.")
        if receipt.discrepancy_alert and not receipt.get("resolution_snapshot"):
            _fail("Cần chấp thuận phương án chênh lệch trước khi Submit PR liên kết.")
        _validate_pr(receipt, case, po, doc)
        notify_cases.add(case.name)
    # Chỉ nhận liên kết rõ ràng của Cost Sheet; không suy đoán Case từ PO dùng chung.
    if frappe.has_permission('Trade Cost Sheet', 'read'):
        parents = frappe.get_all('Trade Cost Document Link', filters=dict(document_type='Purchase Receipt',
            document_name=doc.name, is_active=1, parenttype='Trade Cost Sheet'), pluck='parent')
        if parents:
            notify_cases.update(frappe.get_list('Trade Cost Sheet', filters={'name':['in',parents],
                'docstatus':['!=',2], 'status':['!=','Cancelled']}, pluck='trade_case'))
    from logistics_wizard.workflow_events import notify
    for case_id in notify_cases:
        notify(case_id, 'cost_allocation', purchase_receipt=doc.name,
            message='PR đã duyệt. Mở Chi phí để xác minh điều kiện và xem trước phân bổ.')


@_post
def sync_warehouse_inspection_from_purchase_receipt(receipt_name: str, quantity_uom: str):
    """Explicit count refresh from one Submitted PR; quantity_uom declares the
    existing scalar warehouse counts' unit. No automatic inference or sum of
    incompatible stock UOMs, and no rejected-to-damaged inference.
    """
    receipt, case, po = _context(receipt_name, write=True, lock=True)
    if not receipt.get("purchase_receipt"):
        _fail("Link a Submitted Purchase Receipt first.")
    pr = frappe.get_doc("Purchase Receipt", receipt.purchase_receipt, for_update=True)
    _permission(pr, "read")
    _validate_pr(receipt, case, po, pr, lock=True)
    if pr.docstatus != 1:
        _fail("Only a Submitted Purchase Receipt can supply receipt quantities.")
    if not quantity_uom or any(row.get("stock_uom") != quantity_uom for row in pr.items):
        _fail("Declare the warehouse counts' Stock UOM; all PR rows must share that exact UOM.")
    if receipt.get("damaged_qty") or any(row.get("rejected_qty") for row in pr.items):
        _fail("Rejected quantities are not proof of damage. Preserve/manual-review damaged quantities using inspection.")
    from logistics_wizard.doctype.trade_warehouse_receipt.trade_warehouse_receipt import (
        rounded_warehouse_quantity,
        validate_warehouse_quantity,
    )
    total = Decimal(0)
    for row in pr.items:
        # Respect the actual ERPNext DocField precision, not a business tolerance.
        quantity = validate_warehouse_quantity(row.get("received_stock_qty"), "received_stock_qty")
        total += rounded_warehouse_quantity(quantity, row.precision("received_stock_qty"))
    from logistics_wizard.warehouse_engine.api import record_warehouse_inspection
    result = record_warehouse_inspection(receipt_name=receipt.name, received_qty=float(total),
        damaged_qty=0, container_seal_intact=receipt.get("container_seal_intact", 1),
        finalize_if_clean=False)
    result.update(source_purchase_receipt=pr.name, quantity_uom=quantity_uom,
                  quantity_basis="USER_DECLARED_STOCK_UOM_SINGLE_PR")
    return result
