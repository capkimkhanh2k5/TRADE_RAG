# Copyright (c) 2026, Logistics Wizard and contributors
# For license information, please see license.txt

"""
warehouse_engine.api — Public API Facade & Section 3.4 Data Contract
=====================================================================
Implements:
- get_case_warehouse_status(case_id)   [Section 3.4 exact contract]
- schedule_warehouse_receiving(case_id, ...)
- record_warehouse_inspection(receipt_name, ...)
- on_purchase_receipt_submit(doc, method=None)
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

try:
    import frappe
except ImportError:
    frappe = None

from logistics_wizard.doctype.trade_warehouse_receipt.trade_warehouse_receipt import (
    TradeWarehouseReceipt,
    validate_warehouse_quantity,
    warehouse_quantity_difference,
    warehouse_inspection_timestamp,
)
from logistics_wizard.doctype.trade_warehouse_receipt import trade_warehouse_receipt as _controller

# Existing standalone models deliberately run without the Frappe Document
# runtime. This is fixed at import, never a request argument or a DB fallback.
_FRAPPE_RUNTIME = _controller.frappe is not None


def _frappe_whitelist(write=False):
    if frappe and hasattr(frappe, "whitelist"):
        return frappe.whitelist(methods=["POST"] if write else ["GET", "POST"])
    return lambda fn: fn


def _runtime_access():
    if not _FRAPPE_RUNTIME:
        return
    user = getattr(getattr(frappe, "session", None), "user", None)
    if not user or user == "Guest":
        raise getattr(frappe, "PermissionError", PermissionError)("An authenticated warehouse user is required.")
    if not is_frappe_db_ready():
        raise RuntimeError("Warehouse database is unavailable; no standalone fallback in Frappe runtime.")


def _check_permission(doc, ptype="read"):
    if _FRAPPE_RUNTIME and not frappe.has_permission(doc.doctype, ptype=ptype, doc=doc):
        raise getattr(frappe, "PermissionError", PermissionError)(f"Permission denied: {doc.doctype} ({ptype}).")


def _case_access(case_id):
    if _FRAPPE_RUNTIME:
        case = frappe.get_doc("Trade Case", case_id)
        _check_permission(case)
        return case


def _readable(doctype, name):
    try:
        doc = frappe.get_doc(doctype, name)
        return bool(frappe.has_permission(doctype, ptype="read", doc=doc))
    except Exception:
        return False


class InMemoryWarehouseStore:
    """In-memory store enabling fast standalone unit testing without MariaDB."""

    def __init__(self):
        self.receipts: Dict[str, Dict[str, Any]] = {}
        self._seq: int = 0

    def reset(self) -> None:
        self.receipts.clear()
        self._seq = 0

    def next_name(self) -> str:
        self._seq += 1
        return f"TWHR-{datetime.now().year}-{self._seq:05d}"

    def save(self, doc_dict: Dict[str, Any]) -> Dict[str, Any]:
        name = doc_dict.get("name") or self.next_name()
        doc_dict["name"] = name
        self.receipts[name] = doc_dict
        return doc_dict

    def get(self, name: str) -> Optional[Dict[str, Any]]:
        return self.receipts.get(name)

    def list_by_case(self, case_id: str) -> List[Dict[str, Any]]:
        return [
            r for r in self.receipts.values()
            if str(r.get("trade_case") or "") == str(case_id)
        ]


in_memory_warehouse_store = InMemoryWarehouseStore()


def is_frappe_db_ready() -> bool:
    if not (frappe and getattr(frappe, "db", None)):
        return False
    exists_fn = getattr(frappe.db, "exists", None)
    if not callable(exists_fn):
        return False
    try:
        return bool(exists_fn("DocType", "Trade Warehouse Receipt"))
    except Exception:
        return False


def _to_dict(doc: Any) -> Dict[str, Any]:
    if isinstance(doc, dict):
        return dict(doc)
    if callable(getattr(doc, "as_dict", None)):
        return doc.as_dict()
    return dict(doc.__dict__)


def _fetch_latest_receipt(case_id: str) -> Optional[Dict[str, Any]]:
    if is_frappe_db_ready():
        names = frappe.get_all(
            "Trade Warehouse Receipt",
            filters={"trade_case": case_id},
            pluck="name",
            order_by="modified desc",
            limit=1,
        ) or []
        if not names:
            return None
        return _to_dict(frappe.get_doc("Trade Warehouse Receipt", names[0]))

    rows = in_memory_warehouse_store.list_by_case(case_id)
    return rows[-1] if rows else None


@_frappe_whitelist()
def get_case_warehouse_status(case_id: str) -> Dict[str, Any]:
    """
    Exact Section 3.4 API contract for Trade Case Overview:
    logistics_wizard.warehouse_engine.api.get_case_warehouse_status(case_id)
    """
    cid = str(case_id or "").strip()
    _runtime_access()
    _case_access(cid)
    rec = _fetch_latest_receipt(cid)
    return _warehouse_status(cid, rec)


@_frappe_whitelist()
def get_warehouse_receipt_status(receipt_name: str) -> Dict[str, Any]:
    """Read exactly this form's receipt, rather than another latest case receipt."""
    _runtime_access()
    if is_frappe_db_ready():
        doc = frappe.get_doc("Trade Warehouse Receipt", receipt_name)
        _check_permission(doc)
        rec = _to_dict(doc)
    else:
        rec = in_memory_warehouse_store.get(receipt_name)
    if not rec:
        raise ValueError("Warehouse receipt does not exist.")
    _case_access(rec["trade_case"])
    return _warehouse_status(rec["trade_case"], rec)


def _warehouse_status(cid, rec):
    if not rec:
        return {
            "inspection_completed": False,
            "purchase_receipt_docstatus": None,
            "stock_receipt_effective": False,
            "purchase_receipt_verification": "NOT_LINKED",
            "case_id": cid,
            "has_receipt": False,
            "receipt_name": None,
            "expected_arrival": None,
            "warehouse": None,
            "receiving_status": "NOT READY",
            "expected_qty": 0,
            "received_qty": None,
            "missing_qty": 0,
            "damaged_qty": 0,
            "space_reserved": False,
            "receiving_team": None,
            "discrepancy_alert": False,
            "discrepancy_details": None,
            "purchase_receipt": None,
            "delivery_note": None,
        }

    status = str(rec.get("receiving_status") or "NOT READY")
    rec_qty = rec.get("received_qty")
    if (
        status in ("NOT READY", "SCHEDULED", "IN PROGRESS")
        and not rec.get("inspected_at")
        and (rec_qty is None or float(rec_qty) == 0)
    ):
        rec_qty_out = None
    else:
        rec_qty_out = float(rec_qty or 0)

    from .purchase_receipt import get_purchase_receipt_verification
    verification = get_purchase_receipt_verification(rec)
    precision = None
    context = {"permissions": {"write": False, "create_pr": False, "link_pr": False, "read_pr": False}}
    if _FRAPPE_RUNTIME:
        doc = frappe.get_doc("Trade Warehouse Receipt", rec["name"])
        _check_permission(doc)
        case = _case_access(cid)
        po_name = case.get("purchase_order")
        po_readable = bool(po_name and _readable("Purchase Order", po_name))
        can_write = bool(frappe.has_permission(doc.doctype, ptype="write", doc=doc))
        import_case = case.get("trade_type") == "Import" and rec.get("trade_type") == "Import"
        pr_name = rec.get("purchase_receipt")
        read_pr = bool(pr_name and _readable("Purchase Receipt", pr_name))
        if pr_name and not read_pr:
            rec = dict(rec, purchase_receipt=None)
            verification = {"purchase_receipt_docstatus": None, "stock_receipt_effective": False,
                            "purchase_receipt_verification": "UNVERIFIED"}
        context = {
            "trade_type": case.get("trade_type"),
            "company": case.get("company"),
            "purchase_order": po_name if po_readable else None,
            "permissions": {"write": can_write, "read_pr": read_pr,
                "create_pr": bool(can_write and import_case and po_readable and frappe.has_permission("Purchase Receipt", ptype="create")),
                "link_pr": bool(can_write and import_case and po_readable and frappe.has_permission("Purchase Receipt", ptype="read"))},
        }
        precision = max(doc.precision("expected_qty"), doc.precision("received_qty"))
        if import_case:
            from .purchase_receipt import case_purchase_receipts
            context["case_purchase_receipts"] = case_purchase_receipts(cid, {**rec, **verification})
    recovery = {}
    stock_uom = rec.get("resolution_stock_uom") or None
    po_remaining_qty = None
    po_unreceived_qty = None
    po_status = None
    resolution_evidence_name = None
    attached_files = []
    if _FRAPPE_RUNTIME:
        if po_name and po_readable:
            po_status = frappe.db.get_value("Purchase Order", po_name, "status")
            po_items_meta = frappe.get_all(
                "Purchase Order Item",
                filters={"parent": po_name},
                fields=["stock_uom", "qty", "received_qty", "conversion_factor"],
            )
            if len(po_items_meta) == 1:
                p0 = po_items_meta[0]
                stock_uom = stock_uom or p0.get("stock_uom")
                po_unreceived_qty = max(float(p0.get("qty") or 0) - float(p0.get("received_qty") or 0), 0.0) * float(p0.get("conversion_factor") or 1)
                po_remaining_qty = 0.0 if po_status == "Closed" else po_unreceived_qty
        if rec.get("resolution_evidence"):
            resolution_evidence_name = frappe.db.get_value("File", rec.get("resolution_evidence"), "file_name")
        attached_files = frappe.get_all(
            "File",
            filters={"attached_to_doctype": "Trade Warehouse Receipt", "attached_to_name": rec.get("name")},
            fields=["name", "file_name"],
            order_by="creation desc",
        )
        if rec.get("discrepancy_alert"):
            from .discrepancy import status as recovery_status
            recovery = recovery_status(rec)
            if po_status == "Closed":
                po_remaining_qty = 0.0
            elif recovery.get("po_remaining_qty") is not None:
                po_remaining_qty = recovery.get("po_remaining_qty")
    recovered = bool(recovery.get("verified"))
    return {
        **context,
        **verification,
        "stock_uom": stock_uom,
        "po_status": po_status,
        "po_remaining_qty": po_remaining_qty,
        "po_unreceived_qty": po_unreceived_qty,
        "resolution_evidence": rec.get("resolution_evidence"),
        "resolution_evidence_name": resolution_evidence_name,
        "attached_evidence_files": attached_files,
        "discrepancy_resolution": recovery,
        "discrepancy_resolved": recovered,
        "warehouse_ready": bool(verification.get("stock_receipt_effective") and
                                (recovered or (status == "COMPLETED" and not rec.get("discrepancy_alert")))),
        "inspection_completed": status == "COMPLETED",
        "case_id": cid,
        "has_receipt": True,
        "receipt_name": rec.get("name"),
        "expected_arrival": str(rec.get("expected_arrival")) if rec.get("expected_arrival") else None,
        "actual_arrival": str(rec.get("actual_arrival")) if rec.get("actual_arrival") else None,
        "warehouse": rec.get("warehouse"),
        "receiving_status": status,
        "expected_qty": float(rec.get("expected_qty") or 0),
        "received_qty": rec_qty_out,
        "missing_qty": float(rec.get("missing_qty") or 0),
        "damaged_qty": float(rec.get("damaged_qty") or 0),
        "accepted_qty": warehouse_quantity_difference(rec_qty_out, rec.get("damaged_qty") or 0) if rec_qty_out is not None else None,
        "excess_qty": max(warehouse_quantity_difference(rec_qty_out, rec.get("expected_qty") or 0, precision), 0.0) if rec_qty_out is not None else None,
        "shipment_tracking": rec.get("shipment_tracking"),
        "inspected_by": rec.get("inspected_by"),
        "inspected_at": str(rec.get("inspected_at")) if rec.get("inspected_at") else None,
        "space_reserved": bool(int(rec.get("space_reserved") or 0)),
        "receiving_team": rec.get("receiving_team"),
        "container_seal_intact": bool(
            int(rec.get("container_seal_intact") if rec.get("container_seal_intact") is not None else 1)
        ),
        "discrepancy_alert": bool(int(rec.get("discrepancy_alert") or 0)),
        "discrepancy_details": rec.get("discrepancy_details") or None,
        "purchase_receipt": rec.get("purchase_receipt") or None,
        "delivery_note": rec.get("delivery_note") or None,
    }


_UNSET = object()


@_frappe_whitelist(write=True)
def schedule_warehouse_receiving(
    case_id: str,
    warehouse: str,
    expected_arrival: Optional[str] = None,
    expected_qty: Any = _UNSET,
    space_reserved: Optional[int] = None,
    receiving_team: Optional[str] = None,
    shipment_tracking: Optional[str] = None,
    trade_type: Optional[str] = None,
) -> Dict[str, Any]:
    """Create or update a Trade Warehouse Receipt plan for a Trade Case."""
    cid = str(case_id or "").strip()
    _runtime_access()
    case = _case_access(cid)
    if case:
        if trade_type and trade_type != case.get("trade_type"):
            frappe.throw("Receiving trade type must match Trade Case.")
        trade_type = case.get("trade_type")
    if not cid:
        return {"success": False, "error": "Trade Case ID là bắt buộc."}

    has_expected_qty = expected_qty is not _UNSET
    try:
        if has_expected_qty:
            expected_qty = validate_warehouse_quantity(expected_qty, "expected_qty")
    except Exception as exc:
        return {"success": False, "error": str(exc)}

    use_db = is_frappe_db_ready()
    if use_db:
        existing_name = frappe.db.get_value(
            "Trade Warehouse Receipt", {"trade_case": cid}, "name"
        )
        if existing_name:
            doc = frappe.get_doc("Trade Warehouse Receipt", existing_name)
            _check_permission(doc, "write")
            if case and doc.get("trade_type") != case.get("trade_type"):
                frappe.throw("Existing warehouse receipt trade type does not match Trade Case; review it explicitly.")
        else:
            doc = frappe.get_doc(
                {
                    "doctype": "Trade Warehouse Receipt",
                    "trade_case": cid,
                    "trade_type": trade_type or "Import",
                }
            )
            _check_permission(doc, "create")
        doc.warehouse = warehouse
        if expected_arrival is not None:
            doc.expected_arrival = expected_arrival
        if has_expected_qty or not existing_name:
            doc.expected_qty = expected_qty if has_expected_qty else 0
        if space_reserved is not None or not existing_name:
            doc.space_reserved = int(space_reserved or 0) if space_reserved is not None else 1
        if receiving_team is not None:
            doc.receiving_team = receiving_team
        if shipment_tracking is not None:
            doc.shipment_tracking = shipment_tracking
        if doc.receiving_status == "NOT READY" and int(doc.space_reserved or 0) == 1:
            doc.receiving_status = "SCHEDULED"

        if existing_name:
            doc.save()
        else:
            doc.insert()
        saved = _to_dict(doc)
    else:
        existing = _fetch_latest_receipt(cid)
        raw = dict(existing) if existing else {
            "trade_case": cid,
            "trade_type": trade_type or "Import",
            "receiving_status": "NOT READY",
        }
        raw["warehouse"] = warehouse
        if expected_arrival is not None:
            raw["expected_arrival"] = expected_arrival
        if has_expected_qty or not existing:
            raw["expected_qty"] = expected_qty if has_expected_qty else 0
        if space_reserved is not None or not existing:
            raw["space_reserved"] = int(space_reserved or 0) if space_reserved is not None else 1
        if receiving_team is not None:
            raw["receiving_team"] = receiving_team
        if shipment_tracking is not None:
            raw["shipment_tracking"] = shipment_tracking
        if raw.get("receiving_status") == "NOT READY" and int(raw.get("space_reserved") or 0) == 1:
            raw["receiving_status"] = "SCHEDULED"

        wh = TradeWarehouseReceipt(raw)
        wh.validate()
        saved = in_memory_warehouse_store.save(wh.as_dict())

    return {
        "success": True,
        "name": saved["name"],
        "case_id": cid,
        "warehouse": saved.get("warehouse"),
        "receiving_status": saved.get("receiving_status"),
        "expected_qty": saved.get("expected_qty"),
        "space_reserved": bool(int(saved.get("space_reserved") or 0)),
    }


@_frappe_whitelist(write=True)
def record_warehouse_inspection(
    receipt_name: str,
    received_qty: float,
    damaged_qty: float = 0,
    container_seal_intact: int = 1,
    actual_arrival: Optional[str] = None,
    purchase_receipt: Optional[str] = None,
    delivery_note: Optional[str] = None,
    finalize_if_clean: bool = True,
    remarks: Optional[str] = None,
    user: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Record physical unloading & KCS inspection quantities.
    - If missing/excess/damaged quantity > 0 or seal broken -> marks DISCREPANCY
      and automatically raises a Warehouse Discrepancy exception (Scenario 4).
    - If clean and finalize_if_clean=True -> marks COMPLETED.
    """
    _runtime_access()
    try:
        received_qty = validate_warehouse_quantity(received_qty, "received_qty")
        damaged_qty = validate_warehouse_quantity(damaged_qty, "damaged_qty")
        container_seal_intact = int(container_seal_intact)
        if isinstance(finalize_if_clean, str):
            if finalize_if_clean.lower() not in ("true", "false", "1", "0"):
                raise ValueError("finalize_if_clean must be a Boolean.")
            finalize_if_clean = finalize_if_clean.lower() in ("true", "1")
    except Exception as exc:
        return {"success": False, "error": str(exc)}

    use_db = is_frappe_db_ready()
    if use_db:
        if not frappe.db.exists("Trade Warehouse Receipt", receipt_name):
            return {"success": False, "error": f"Không tìm thấy phiếu kho '{receipt_name}'."}
        doc = frappe.get_doc("Trade Warehouse Receipt", receipt_name)
        _check_permission(doc, "write")
        _case_access(doc.trade_case)
        doc.received_qty = received_qty
        doc.damaged_qty = damaged_qty
        doc.container_seal_intact = container_seal_intact
        if actual_arrival:
            doc.actual_arrival = actual_arrival
        if purchase_receipt:
            doc.purchase_receipt = purchase_receipt
        if delivery_note:
            doc.delivery_note = delivery_note
        if remarks is not None:
            doc.remarks = remarks
        if _FRAPPE_RUNTIME:
            doc.inspected_by = frappe.session.user
            doc.inspected_at = warehouse_inspection_timestamp()
        elif user:
            doc.inspected_by = user
        # The controller overrides any discrepancy to DISCREPANCY. Select the
        # requested clean status before one save, avoiding a second write/hook.
        doc.receiving_status = "COMPLETED" if finalize_if_clean else "INSPECTING"
        try:
            doc.save()
        except Exception as exc:
            if _FRAPPE_RUNTIME:
                raise  # Frappe must see the error to roll back the POST transaction.
            return {"success": False, "error": str(exc)}
        saved = _to_dict(doc)
    else:
        raw = in_memory_warehouse_store.get(receipt_name)
        if not raw:
            return {"success": False, "error": f"Không tìm thấy phiếu kho '{receipt_name}'."}
        updated = dict(raw)
        updated["received_qty"] = received_qty
        updated["damaged_qty"] = damaged_qty
        updated["container_seal_intact"] = container_seal_intact
        if actual_arrival:
            updated["actual_arrival"] = actual_arrival
        if purchase_receipt:
            updated["purchase_receipt"] = purchase_receipt
        if delivery_note:
            updated["delivery_note"] = delivery_note
        if remarks is not None:
            updated["remarks"] = remarks
        if user:
            updated["inspected_by"] = user
        updated["receiving_status"] = "INSPECTING"

        wh = TradeWarehouseReceipt(updated)
        try:
            wh.validate()
        except Exception as exc:
            return {"success": False, "error": str(exc)}
        if int(wh.discrepancy_alert or 0) == 0 and finalize_if_clean:
            wh.receiving_status = "COMPLETED"
        saved = in_memory_warehouse_store.save(wh.as_dict())
        if int(wh.discrepancy_alert or 0) == 1:
            wh.name = saved["name"]
            wh._trigger_discrepancy_exception()

    precision_fn = getattr(doc if use_db else wh, "precision", None)
    precision = max(precision_fn("expected_qty"), precision_fn("received_qty")) if callable(precision_fn) else None
    return {
        "success": True,
        "name": saved["name"],
        "case_id": saved.get("trade_case"),
        "receiving_status": saved.get("receiving_status"),
        "expected_qty": float(saved.get("expected_qty") or 0),
        "received_qty": float(saved.get("received_qty") or 0),
        "missing_qty": float(saved.get("missing_qty") or 0),
        "damaged_qty": float(saved.get("damaged_qty") or 0),
        "accepted_qty": warehouse_quantity_difference(saved["received_qty"], saved["damaged_qty"]),
        "excess_qty": max(warehouse_quantity_difference(saved["received_qty"], saved["expected_qty"], precision), 0.0),
        "discrepancy_alert": bool(int(saved.get("discrepancy_alert") or 0)),
        "discrepancy_details": saved.get("discrepancy_details") or None,
    }


def on_purchase_receipt_submit(doc, method=None) -> None:
    """Validate explicit M5 linkage; do not infer ownership from a shared PO."""
    if not is_frappe_db_ready():
        return
    from .purchase_receipt import on_purchase_receipt_submit as validate_submission
    validate_submission(doc, method)


__all__ = [
    "InMemoryWarehouseStore",
    "in_memory_warehouse_store",
    "is_frappe_db_ready",
    "get_case_warehouse_status",
    "get_warehouse_receipt_status",
    "schedule_warehouse_receiving",
    "record_warehouse_inspection",
    "on_purchase_receipt_submit",
]
