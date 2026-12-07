# Copyright (c) 2026, Logistics Wizard and contributors
# For license information, please see license.txt

from datetime import datetime

try:
    import frappe
    from frappe import _
    from frappe.model.document import Document
except ImportError:
    frappe = None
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


class ShipmentException(Document):
    """
    Unified Trade & Shipment Exception DocType (Module 6).
    Covers all 8 exception rules across Shipment, Document, Customs, Costing, and Warehouse,
    with ownership assignment, escalation levels, audit trail, and Trade Case health rollup.
    """

    def validate(self):
        if not getattr(self, "trade_case", None) and not getattr(self, "shipment_tracking", None):
            _raise_validation_error(
                _("Sự cố phải gắn với ít nhất một Hồ sơ XNK (Trade Case) hoặc Vận đơn (Shipment Tracking).")
            )

        # Backfill linked Trade Case, Shipment Tracking, Purchase Order, Carrier, Container in DB mode
        has_db = bool(frappe and getattr(frappe, "db", None))
        is_new_doc = bool(self.is_new()) if hasattr(self, "is_new") else True
        if has_db and is_new_doc and not getattr(self, "trade_case", None) and getattr(self, "shipment_tracking", None):
            if frappe.db.exists("Shipment Tracking", self.shipment_tracking):
                tc = frappe.db.get_value("Shipment Tracking", self.shipment_tracking, "trade_case")
                if tc:
                    self.trade_case = tc

        if has_db and getattr(self, "trade_case", None) and (
            (is_new_doc and not getattr(self, "shipment_tracking", None))
            or not getattr(self, "purchase_order", None)
        ):
            if frappe.db.exists("Trade Case", self.trade_case):
                tc_row = frappe.db.get_value(
                    "Trade Case",
                    self.trade_case,
                    ["shipment_tracking", "purchase_order"],
                    as_dict=True,
                ) or {}
                if is_new_doc and not getattr(self, "shipment_tracking", None) and tc_row.get("shipment_tracking"):
                    self.shipment_tracking = tc_row["shipment_tracking"]
                if not getattr(self, "purchase_order", None) and tc_row.get("purchase_order"):
                    self.purchase_order = tc_row["purchase_order"]

        if has_db and getattr(self, "shipment_tracking", None) and (
            not getattr(self, "carrier", None) or not getattr(self, "container_id", None)
        ):
            if frappe.db.exists("Shipment Tracking", self.shipment_tracking):
                shp_row = frappe.db.get_value(
                    "Shipment Tracking",
                    self.shipment_tracking,
                    ["carrier", "container_id"],
                    as_dict=True,
                ) or {}
                if not getattr(self, "carrier", None) and shp_row.get("carrier"):
                    self.carrier = shp_row["carrier"]
                if not getattr(self, "container_id", None) and shp_row.get("container_id"):
                    self.container_id = shp_row["container_id"]

        if not getattr(self, "status", None):
            self.status = "Open"
        if not getattr(self, "severity", None):
            self.severity = "Warning"
        if not getattr(self, "raised_at", None):
            self.raised_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if not getattr(self, "title", None):
            exc_type = getattr(self, "exception_type", "Exception")
            desc = str(getattr(self, "description", "") or "")
            self.title = f"{exc_type}: {desc[:90]}" if desc else str(exc_type)

        if self.status in ("Resolved", "Closed"):
            if not getattr(self, "resolved_at", None):
                self.resolved_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if not getattr(self, "resolved_by", None):
                self.resolved_by = _get_current_user()

        if frappe and isinstance(getattr(getattr(frappe,'local',None),'site',None),str):
            from logistics_wizard.exception_engine.operations import validate_exception
            validate_exception(self)

    def _trigger_case_health_rollup(self):
        case_id = getattr(self, "trade_case", None)
        if not case_id:
            return
        if frappe and getattr(frappe.flags,'m6_batch',False):
            return
        try:
            from logistics_wizard.exception_engine.api import sync_trade_case_exception_and_health
            sync_trade_case_exception_and_health(case_id)
        except Exception:
            if frappe and isinstance(getattr(getattr(frappe,'local',None),'site',None),str):
                raise

    def after_insert(self):
        self._trigger_case_health_rollup()

    def on_update(self):
        self._trigger_case_health_rollup()

    def after_delete(self):
        self._trigger_case_health_rollup()
