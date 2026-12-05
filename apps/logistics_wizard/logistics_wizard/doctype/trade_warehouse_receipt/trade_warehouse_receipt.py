# Copyright (c) 2026, Logistics Wizard and contributors
# For license information, please see license.txt

from datetime import datetime
from decimal import Decimal, ROUND_HALF_EVEN
from math import isfinite

try:
    import frappe
    from frappe import _
    from frappe.model.document import Document
    from frappe.utils import flt as _erp_flt
    from frappe.utils import now as _erp_now
except ImportError:
    frappe = None
    _erp_flt = None
    _erp_now = None
    _ = lambda msg: msg

    class Document:
        def __init__(self, *args, **kwargs):
            self.__dict__.update(kwargs)
            if args and isinstance(args[0], dict):
                self.__dict__.update(args[0])

        def get(self, key, default=None):
            return getattr(self, key, default)

        def set(self, key, value):
            setattr(self, key, value)

        def as_dict(self):
            return dict(self.__dict__)


def _raise_validation_error(msg: str) -> None:
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(msg)
    raise ValueError(msg)


def _get_current_user() -> str:
    if frappe and getattr(frappe, "session", None) and getattr(frappe.session, "user", None):
        return str(frappe.session.user)
    return "Administrator"


def validate_warehouse_quantity(value, fieldname: str) -> float:
    """Accept only finite, non-negative quantities; never coerce invalid input to zero."""
    try:
        if isinstance(value, bool):
            raise ValueError("Boolean is not a warehouse quantity")
        quantity = float(value)
    except (TypeError, ValueError, OverflowError):
        _raise_validation_error(_("{0}: Số lượng phải là một số hợp lệ.").format(fieldname))
    if not isfinite(quantity) or quantity < 0:
        _raise_validation_error(_("{0}: Số lượng phải hữu hạn và không được âm.").format(fieldname))
    return quantity


def warehouse_inspection_timestamp():
    return _erp_now() if _erp_now is not None else datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def rounded_warehouse_quantity(value, precision) -> Decimal:
    """Use ERPNext's configured rounding; the fallback is for standalone tests."""
    if _erp_flt is not None:
        return Decimal(str(_erp_flt(value, precision)))
    return Decimal(str(value)).quantize(Decimal(1).scaleb(-precision), rounding=ROUND_HALF_EVEN)


def warehouse_quantity_difference(left, right, precision=None) -> float:
    """Decimal subtraction, using existing DocField precision when available.

    Standalone documents have no metadata: preserve their full decimal inputs.
    This adds no business epsilon and does not change DocField/DB precision.
    """
    lhs, rhs = Decimal(str(left)), Decimal(str(right))
    if precision is not None:
        lhs = rounded_warehouse_quantity(left, precision)
        rhs = rounded_warehouse_quantity(right, precision)
    return float(lhs - rhs)


class TradeWarehouseReceipt(Document):
    """
    Warehouse Receiving & Inspection record for a Trade Case (Section 3.4 & Scenario 4).
    Tracks warehouse reservation, unloading inspection, Expected vs Received/Missing/Damaged
    quantities, ERPNext Purchase Receipt link, and auto-triggers Warehouse Discrepancy alerts.
    """

    VALID_STATUSES = (
        "NOT READY",
        "SCHEDULED",
        "IN PROGRESS",
        "INSPECTING",
        "DISCREPANCY",
        "COMPLETED",
    )

    def validate(self):
        old = self.get_doc_before_save() if callable(getattr(self, "get_doc_before_save", None)) else None
        if frappe and isinstance(getattr(getattr(frappe, "local", None), "site", None), str):
            from logistics_wizard.warehouse_engine.discrepancy import validate_approval_fields
            validate_approval_fields(self, old)
        if old and old.get("discrepancy_alert") and old.get("inspected_at"):
            fields = ("trade_case", "shipment_tracking", "expected_qty", "received_qty", "damaged_qty",
                      "container_seal_intact", "inspected_at", "inspected_by")
            if any(old.get(key) != self.get(key) for key in fields):
                _raise_validation_error(_("Giữ nguyên số kiểm đếm và bằng chứng chênh lệch gốc; ghi kết quả xử lý trong Action/ghi chú và chứng từ ERPNext."))
        if frappe and getattr(frappe, "db", None):
            from logistics_wizard.warehouse_engine.purchase_receipt import validate_receipt_link
            validate_receipt_link(self)
        if not getattr(self, "naming_series", None):
            self.naming_series = "TWHR-.YYYY.-.#####"
        if not getattr(self, "trade_type", None):
            self.trade_type = "Import"
        if not getattr(self, "receiving_status", None):
            self.receiving_status = "NOT READY"
        if self.receiving_status not in self.VALID_STATUSES:
            _raise_validation_error(
                _("Trạng thái tiếp nhận kho không hợp lệ: {0}").format(self.receiving_status)
            )

        expected = validate_warehouse_quantity(getattr(self, "expected_qty", 0), "expected_qty")
        damaged = validate_warehouse_quantity(getattr(self, "damaged_qty", 0), "damaged_qty")
        received_raw = getattr(self, "received_qty", None)
        counted_status = self.receiving_status in ("INSPECTING", "DISCREPANCY", "COMPLETED")
        recorded_inspection = bool(getattr(self, "inspected_at", None))
        if received_raw is None and (counted_status or recorded_inspection):
            _raise_validation_error(_("received_qty: Phải nhập số lượng thực nhận khi kiểm đếm (có thể bằng 0)."))
        received = (
            validate_warehouse_quantity(received_raw, "received_qty")
            if received_raw is not None else None
        )
        seal_intact = int(getattr(self, "container_seal_intact", 1) if getattr(self, "container_seal_intact", None) is not None else 1)

        if damaged > (received if received is not None else 0):
            _raise_validation_error(
                _("Số lượng hư hỏng ({0}) không thể lớn hơn số lượng thực nhận ({1}).").format(
                    damaged, received if received is not None else 0
                )
            )
        self.expected_qty = expected
        self.received_qty = received
        self.damaged_qty = damaged

        has_count = (
            received is not None
            and (received > 0 or counted_status or recorded_inspection)
        )
        if has_count:
            if frappe:
                old = self.get_doc_before_save()
                inspection_fields = ("received_qty", "damaged_qty", "container_seal_intact",
                                     "receiving_status", "inspected_by", "inspected_at")
                def same_value(key):
                    before, after = old.get(key), getattr(self, key, None)
                    if key == "inspected_at":
                        return str(before or "") == str(after or "")
                    return before == after  # 8 and 8.0 match; None and 0 do not.
                changed = not old or any(not same_value(key) for key in inspection_fields)
                if changed:
                    actor = getattr(getattr(frappe, "session", None), "user", None)
                    permission = "create" if self.is_new() else "write"
                    if not actor or actor == "Guest" or not frappe.has_permission("Trade Warehouse Receipt", ptype=permission, doc=self):
                        raise getattr(frappe, "PermissionError", PermissionError)("Inspection requires an authenticated warehouse actor with document permission.")
                    self.inspected_by = actor
                    self.inspected_at = warehouse_inspection_timestamp()
            rec_val = received
            precision_fn = getattr(self, "precision", None)
            precision = max(precision_fn("expected_qty"), precision_fn("received_qty")) if callable(precision_fn) else None
            difference = warehouse_quantity_difference(expected, rec_val, precision)
            missing = max(difference, 0.0)
            excess = max(-difference, 0.0)
            self.missing_qty = missing

            has_discrepancy = (missing > 0) or (excess > 0) or (damaged > 0) or (seal_intact == 0)
            self.discrepancy_alert = 1 if has_discrepancy else 0

            if has_discrepancy:
                parts = [f"Expected: {expected:g}", f"Received: {rec_val:g}"]
                if missing > 0:
                    parts.append(f"Missing: {missing:g}")
                if excess > 0:
                    parts.append(f"Excess: {excess:g}")
                if damaged > 0:
                    parts.append(f"Damaged: {damaged:g}")
                if seal_intact == 0:
                    parts.append("Seal Broken")
                self.discrepancy_details = f"DISCREPANCY DETECTED ({' / '.join(parts)})"
                # Enforce the same invariant for inspection API and direct DocType saves.
                self.receiving_status = "DISCREPANCY"
            else:
                self.discrepancy_details = ""

            if not getattr(self, "inspected_at", None):
                self.inspected_at = warehouse_inspection_timestamp()
            if not getattr(self, "inspected_by", None):
                self.inspected_by = _get_current_user()
        else:
            self.missing_qty = 0.0
            self.discrepancy_alert = 0
            self.discrepancy_details = ""
            if (
                self.receiving_status == "NOT READY"
                and int(getattr(self, "space_reserved", 0) or 0) == 1
                and getattr(self, "expected_arrival", None)
            ):
                self.receiving_status = "SCHEDULED"

    def _trigger_discrepancy_exception(self):
        if int(getattr(self, "discrepancy_alert", 0) or 0) != 1:
            return
        case_id = getattr(self, "trade_case", None)
        if not case_id:
            return
        try:
            if frappe and isinstance(getattr(getattr(frappe, "local", None), "site", None), str):
                from logistics_wizard.warehouse_engine.discrepancy import status
                if status(self).get("verified"):
                    return
            from logistics_wizard.exception_engine.api import raise_exception_from_rule
            raise_exception_from_rule(
                case_id=case_id,
                rule_code="RULE_08_WAREHOUSE_DISCREPANCY",
                exception_type="Warehouse Discrepancy",
                severity="Critical" if float(getattr(self, "damaged_qty", 0) or 0) > 0 or int(getattr(self, "container_seal_intact", 1) or 0) == 0 else "High",
                title=f"Bất thường nhập kho: {getattr(self, 'discrepancy_details', '')}",
                description=getattr(self, "discrepancy_details", "") or "Phát hiện chênh lệch số lượng/hư hỏng khi dỡ container tại kho.",
                department="Warehouse",
                source_module="Warehouse",
                shipment_tracking=getattr(self, "shipment_tracking", None),
                reference_doctype="Trade Warehouse Receipt",
                reference_name=getattr(self, "name", None),
            )
        except Exception:
            pass

    def after_insert(self):
        self._trigger_discrepancy_exception()

    def on_update(self):
        self._trigger_discrepancy_exception()
