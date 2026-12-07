# Copyright (c) 2026, Logistics Wizard and contributors
# For license information, please see license.txt

from datetime import datetime, date
import logging

logger = logging.getLogger("logistics_wizard.trade_case")

try:
    import frappe
    from frappe import _
    from frappe.model.document import Document
except ImportError:
    frappe = None
    _ = lambda x: x
    class Document:
        def __init__(self, *args, **kwargs):
            self.__dict__.update(kwargs)
            if args and isinstance(args[0], dict):
                self.__dict__.update(args[0])

        def get(self, key, default=None):
            return getattr(self, key, default)

        def set(self, key, value):
            setattr(self, key, value)

        def append(self, table_field, value):
            if not hasattr(self, table_field):
                setattr(self, table_field, [])
            table = getattr(self, table_field)
            table.append(value)
            return value

        def as_dict(self):
            return dict(self.__dict__)


class TradeCase(Document):
    """
    Master DocType for Trade Case Overview - Central Operating Dossier for Import/Export shipments.
    Does NOT duplicate operational item rows from Purchase Order or Sales Order.
    Acts as the master case entity linking references and defining stage gates.
    """

    LIFECYCLE_STAGES = [
        "PO",
        "Booking",
        "Export Port",
        "In Transit",
        "Import Port",
        "Customs",
        "Warehouse",
        "Cost Finalization",
        "Closed"
    ]

    HEALTH_STATUSES = [
        "Healthy",
        "Attention",
        "At Risk",
        "Critical"
    ]

    IMPORT_NAMING_SERIES = "IMP-.YYYY.-.####"
    EXPORT_NAMING_SERIES = "EXP-.YYYY.-.####"
    LEGACY_NAMING_SERIES = "TC-.YYYY.-."

    STAGE_GATE_DEFINITIONS = [
        ("GATE_SHIPMENT", "1. Vận đơn đã giao hàng đến đích (ATA Completed)"),
        ("GATE_DOCS", "2. Đủ 100% chứng từ ngoại thương bắt buộc đã duyệt"),
        ("GATE_CUSTOMS", "3. Tờ khai hải quan đã thông quan & hoàn tất nộp thuế"),
        ("GATE_WAREHOUSE", "4. Hàng hóa đã nhập kho và KCS đạt yêu cầu"),
        ("GATE_LCV", "5. Landed Cost Voucher đã lập và phân bổ vào giá vốn"),
        ("GATE_CLEARING", "6. Tài khoản trung gian chi phí đã triệt tiêu về 0.00"),
        ("GATE_EXCEPTIONS", "7. Không còn ngoại lệ đang hoạt động"),
        ("GATE_SETTLEMENT", "8. Hóa đơn & đối soát chi phí")
    ]

    def resolve_naming_series(self):
        """Enforce IMP/EXP naming series by trade_type while preserving legacy TC-* records."""
        existing_name = str(getattr(self, "name", "") or "")
        if existing_name.startswith("TC-"):
            if not getattr(self, "naming_series", None):
                self.naming_series = self.LEGACY_NAMING_SERIES
            return

        current_series = getattr(self, "naming_series", None)
        if getattr(self, "trade_type", None) == "Export":
            if not current_series or current_series in (self.IMPORT_NAMING_SERIES, self.LEGACY_NAMING_SERIES):
                self.naming_series = self.EXPORT_NAMING_SERIES
        else:
            if not current_series or current_series in (self.EXPORT_NAMING_SERIES, self.LEGACY_NAMING_SERIES):
                self.naming_series = self.IMPORT_NAMING_SERIES

    def before_naming(self):
        self.resolve_naming_series()

    def _sync_order_metadata(self, doctype: str, order_name: str, party_field: str):
        """Populate party, currency, amount, and company from linked PO or SO if missing."""
        if not (order_name and frappe and hasattr(frappe, "db") and hasattr(frappe.db, "get_value")):
            return
        try:
            order_data = frappe.db.get_value(
                doctype,
                order_name,
                [party_field, "currency", "grand_total", "company"],
                as_dict=True,
            )
            if order_data and hasattr(order_data, "get"):
                if not getattr(self, party_field, None):
                    setattr(self, party_field, order_data.get(party_field))
                if not getattr(self, "currency", None):
                    self.currency = order_data.get("currency")
                if not getattr(self, "order_amount", None):
                    self.order_amount = order_data.get("grand_total")
                if not getattr(self, "company", None):
                    self.company = order_data.get("company")
        except Exception as exc:
            logger.warning("Failed to sync %s metadata for %s: %s", doctype, order_name, exc)

    def validate(self):
        if not getattr(self, "trade_type", None):
            self.trade_type = "Import"

        self.resolve_naming_series()

        if not getattr(self, "status", None):
            self.status = "Active"

        if not getattr(self, "current_stage", None):
            self.current_stage = "PO"

        if not getattr(self, "overall_health", None):
            self.overall_health = "Healthy"

        if not getattr(self, "priority", None):
            self.priority = "Normal"

        if not getattr(self, "case_title", None):
            ref = getattr(self, "purchase_order", None) or getattr(self, "sales_order", None) or getattr(self, "name", "Mới")
            party = getattr(self, "supplier", None) or getattr(self, "customer", None) or "Đối tác"
            self.case_title = f"{self.trade_type}: {party} ({ref})"

        # Synchronize field aliases
        if getattr(self, "shipping_mode", None) and not getattr(self, "mode", None):
            self.mode = self.shipping_mode
        elif getattr(self, "mode", None) and not getattr(self, "shipping_mode", None):
            self.shipping_mode = self.mode

        if getattr(self, "start_date", None) and not getattr(self, "opened_date", None):
            self.opened_date = self.start_date
        elif getattr(self, "opened_date", None) and not getattr(self, "start_date", None):
            self.start_date = self.opened_date

        if getattr(self, "target_completion_date", None) and not getattr(self, "expected_close_date", None):
            self.expected_close_date = self.target_completion_date
        elif getattr(self, "expected_close_date", None) and not getattr(self, "target_completion_date", None):
            self.target_completion_date = self.expected_close_date

        if getattr(self, "actual_completion_date", None) and not getattr(self, "closed_date", None):
            self.closed_date = self.actual_completion_date
        elif getattr(self, "closed_date", None) and not getattr(self, "actual_completion_date", None):
            self.actual_completion_date = self.closed_date

        # Fetch Reference metadata from Purchase Order / Sales Order if linked and not already set
        self._sync_order_metadata("Purchase Order", getattr(self, "purchase_order", None), "supplier")
        self._sync_order_metadata("Sales Order", getattr(self, "sales_order", None), "customer")

        # Populate stage gate checklist items if empty
        self.populate_default_stage_gate_checklist()
        from logistics_wizard.stage_gate import live, enforce, enforce_transition
        if live():
            old = self.get_doc_before_save()
            enforce_transition(self, old)
            closing = self.status in ('Closed', 'Completed') or self.current_stage == 'Closed'
            already_closed = old and (old.status in ('Closed', 'Completed') or old.current_stage == 'Closed')
            if closing and not already_closed:
                if old and any(old.get(f) != self.get(f) for f in ('trade_type','company','purchase_order','sales_order','shipment_tracking')):
                    frappe.throw('Lưu thay đổi liên kết Case trước khi yêu cầu đóng để xác minh evidence mới.')
                if not bool(getattr(getattr(self, 'flags', None), 'stage_gate_override', False)):
                    enforce(self)


    def populate_default_stage_gate_checklist(self):
        checklist = getattr(self, "stage_gate_checklist", None)
        if checklist is None or len(checklist) == 0:
            self.stage_gate_checklist = []
            for code, label in self.STAGE_GATE_DEFINITIONS:
                item_data = {
                    "gate_code": code,
                    "gate_label": label,
                    "is_mandatory": 1,
                    "status": "Failed"
                }
                self.append("stage_gate_checklist", item_data)

    def can_close(self, validation_results=None):
        # Caller flags/cached counters never substitute for server evidence.
        from logistics_wizard.stage_gate import evaluate
        result = evaluate(self)
        return result['can_close'], result['items']

    def close_case(self, validation_results=None):
        overridden = bool(getattr(getattr(self, 'flags', None), 'stage_gate_override', False))
        checks = []
        if not overridden:
            can_close_flag, checks = self.can_close(validation_results)
            if not can_close_flag:
                failed_reasons = [c["reason"] for c in checks if not c["passed"]]
                msg = _("Không thể đóng hồ sơ {0}: {1}").format(
                    getattr(self, "name", "N/A"), "; ".join(failed_reasons)
                )
                if frappe:
                    frappe.throw(msg)
                else:
                    raise ValueError(msg)

        self.status = "Closed"
        self.current_stage = "Closed"
        self.actual_completion_date = datetime.now().strftime("%Y-%m-%d")
        self.closed_date = self.actual_completion_date
        self.stage_gate_status = "Waived" if overridden else "Passed"
        self.stage_gate_verified_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.stage_gate_verified_by = getattr(getattr(frappe, 'session', None), 'user', None) if frappe else None
        if not overridden:
            for item in (getattr(self, 'stage_gate_checklist', None) or []):
                check = next((c for c in checks if c['code'] == item.get('gate_code')), None)
                if check:
                    item.set('status', 'Waived' if check['status'] == 'NOT_APPLICABLE' else 'Passed')
                    item.set('is_mandatory', int(check['applicable']))
                    item.set('failure_reason', check['status'] + ': ' + check['reason'])
                    item.set('verified_at', self.stage_gate_verified_at)
        return True
