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


def _validate_pr(receipt, case, po, pr, *, allow_cancelled=False, lock=False):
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


def _validate_replacement(receipt, case, po, pr):
    old_name = receipt.get("purchase_receipt")
    if not old_name or old_name == pr.name:
        return
    old = frappe.get_doc("Purchase Receipt", old_name)
    _permission(old, "read")
    _validate_pr(receipt, case, po, old, allow_cancelled=True, lock=True)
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
def create_purchase_receipt_draft(receipt_name: str):
    """Map outstanding PO items, insert Draft and persist the explicit forward Link."""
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
    _validate_pr(receipt, case, po, pr, lock=True)
    pr.insert()  # Normal ERPNext permissions, warehouse, UOM and QI validation.
    receipt.purchase_receipt = pr.name
    receipt.save()
    return _result(pr, reused=False)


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
    for claim in claims:
        receipt, case, po = _context(claim["name"])
        if doc.docstatus != 1:
            _fail("Submit callback requires a Submitted Purchase Receipt.")
        _validate_pr(receipt, case, po, doc)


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
