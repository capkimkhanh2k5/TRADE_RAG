import sys
import types
import unittest
from datetime import date


def _install_frappe_stub(user="ops@example.com", roles=None):
    roles = roles if roles is not None else ["Logistics User"]
    comments = []
    notifications = []

    class PermissionError(Exception):
        pass

    class ValidationError(Exception):
        pass

    class DummyDoc:
        def __init__(self, data):
            self.__dict__.update(data)
            self.flags = types.SimpleNamespace()
            self._before = None

        def get_doc_before_save(self):
            return self._before

        def check_permission(self, action="read"):
            return True

        def add_comment(self, comment_type, text=""):
            comments.append((self.doctype, self.name, text))

        def insert(self, ignore_permissions=False):
            if getattr(self, "doctype", "") == "Notification Log":
                notifications.append(dict(self.__dict__))
            return self

        def save(self):
            return self

    frappe_mod = types.ModuleType("frappe")
    frappe_mod.PermissionError = PermissionError
    frappe_mod.ValidationError = ValidationError
    frappe_mod.session = types.SimpleNamespace(user=user)
    frappe_mod.local = types.SimpleNamespace(site="logistics.local")

    def _throw(msg, exc=None):
        raise (exc or ValidationError)(msg)

    frappe_mod.throw = _throw
    frappe_mod.get_roles = lambda u=None: roles
    frappe_mod.has_permission = lambda dt, ptype="read", doc=None: True
    frappe_mod.log_error = lambda **kw: None
    frappe_mod.get_traceback = lambda: "tb"
    frappe_mod.get_meta = lambda dt: types.SimpleNamespace(has_field=lambda f: f == "link")
    frappe_mod.whitelist = lambda *a, **kw: (lambda fn: fn)
    frappe_mod._ = lambda m: m

    utils_mod = types.ModuleType("frappe.utils")
    utils_mod.cint = lambda v: int(v or 0)
    utils_mod.getdate = lambda v=None: date.fromisoformat(str(v)[:10]) if v else date(2026, 12, 6)
    utils_mod.get_datetime = lambda v=None: v
    utils_mod.now_datetime = lambda: "2026-12-06 12:00:00"
    utils_mod.escape_html = lambda s: str(s).replace("<", "&lt;").replace(">", "&gt;")
    frappe_mod.utils = utils_mod

    store = {
        "Trade Case": {"IMP-2026-0001": DummyDoc({"doctype": "Trade Case", "name": "IMP-2026-0001"})},
        "Trade Action Item": {
            "ACT-001": DummyDoc({
                "doctype": "Trade Action Item",
                "name": "ACT-001",
                "trade_case": "IMP-2026-0001",
                "shipment_exception": "EXC-001",
                "action_title": "Nộp lại C/O",
                "status": "Completed",
                "owner_user": "staff@example.com",
                "owner_name": "Staff A",
                "due_date": "2026-12-01",
                "notes": "Đã xong lần 1",
                "completed_by": "staff@example.com",
                "completed_at": "2026-12-02 10:00:00",
            })
        },
        "Shipment Exception": {},
    }
    store["Trade Action Item"]["ACT-001"]._before = DummyDoc(dict(store["Trade Action Item"]["ACT-001"].__dict__))

    def _get_doc(arg1, arg2=None, for_update=False):
        if isinstance(arg1, dict):
            return DummyDoc(arg1)
        return store[arg1][arg2]

    frappe_mod.get_doc = _get_doc
    frappe_mod.db = types.SimpleNamespace(
        sql=lambda *a, **kw: [],
        get_value=lambda dt, name, field: "Staff A",
        exists=lambda *a, **kw: True,
    )
    frappe_mod.get_all = lambda dt, **kw: (
        [
            {"name": "ACT-002", "trade_case": "IMP-2026-0001", "shipment_exception": "EXC-001", "action_title": "Bổ sung PL", "department": "Logistics", "owner_user": "staff@example.com", "owner_name": "Staff A", "due_date": "2026-12-01", "priority": "High", "status": "Open"},
            {"name": "ACT-003", "trade_case": "IMP-2026-0001", "shipment_exception": None, "action_title": "Kiểm tra hóa đơn", "department": "Accounting", "owner_user": "acc@example.com", "owner_name": "Acc B", "due_date": "2026-12-10", "priority": "Medium", "status": "In Progress"},
        ]
        if dt == "Trade Action Item"
        else [
            {"name": "EXC-001", "trade_case": "IMP-2026-0001", "exception_type": "Missing Document", "title": "Thiếu B/L", "department": "Logistics", "assigned_to": "staff@example.com", "severity": "Critical", "status": "Open", "due_date": "2026-12-02", "escalation_level": 0},
        ]
    )

    sys.modules["frappe"] = frappe_mod
    sys.modules["frappe.utils"] = utils_mod
    return frappe_mod, store, comments, notifications


class TestAdminOpsEnhancements(unittest.TestCase):
    def setUp(self):
        self._saved_frappe = sys.modules.get("frappe")
        self._saved_frappe_utils = sys.modules.get("frappe.utils")
        self._saved_exc_mods = {
            k: sys.modules.pop(k)
            for k in list(sys.modules)
            if "exception_engine" in k
        }

    def tearDown(self):
        for mod_name in list(sys.modules):
            if "exception_engine" in mod_name:
                sys.modules.pop(mod_name, None)
        sys.modules.update(self._saved_exc_mods)
        if self._saved_frappe is not None:
            sys.modules["frappe"] = self._saved_frappe
        else:
            sys.modules.pop("frappe", None)
        if self._saved_frappe_utils is not None:
            sys.modules["frappe.utils"] = self._saved_frappe_utils
        else:
            sys.modules.pop("frappe.utils", None)

    def test_01_deep_link_format_and_assignment_notification(self):
        frappe_mod, _, _, notifications = _install_frappe_stub(user="admin@example.com", roles=["Logistics Manager"])
        import apps.logistics_wizard.logistics_wizard.exception_engine.operations as ops

        link = ops.build_hub_deep_link("IMP-2026-0001", tab="overview", exception_name="EXC-001", action_name="ACT-001")
        self.assertIn("/desk/trade-case-overview?", link)
        self.assertIn("case_id=IMP-2026-0001", link)
        self.assertIn("exception=EXC-001", link)
        self.assertIn("action=ACT-001", link)

        sent = ops.notify_assigned_user("staff@example.com", "Giao việc mới", "IMP-2026-0001", exception_name="EXC-001", action_name="ACT-009")
        self.assertIsNotNone(sent)
        self.assertEqual(len(notifications), 1)
        self.assertEqual(notifications[0]["for_user"], "staff@example.com")
        self.assertEqual(notifications[0]["document_name"], "IMP-2026-0001")
        self.assertIn("/desk/trade-case-overview?", notifications[0]["link"])

    def test_02_reopen_requires_manager_and_reason_and_records_audit(self):
        import importlib
        frappe_mod, store, _, _ = _install_frappe_stub(user="staff@example.com", roles=["Logistics User"])
        import apps.logistics_wizard.logistics_wizard.exception_engine.operations as ops
        ops = importlib.reload(ops)

        with self.assertRaises(frappe_mod.PermissionError):
            ops.reopen_action_item("ACT-001", "Cần làm lại")

        frappe_mod, store, comments, _ = _install_frappe_stub(user="manager@example.com", roles=["Logistics Manager"])
        ops = importlib.reload(ops)

        with self.assertRaises(frappe_mod.ValidationError):
            ops.reopen_action_item("ACT-001", "   ")

        res = ops.reopen_action_item("ACT-001", "Hải quan yêu cầu bổ sung bản gốc", due_date="2026-12-10")
        self.assertTrue(res["success"])
        self.assertEqual(res["status"], "Open")
        doc = store["Trade Action Item"]["ACT-001"]
        self.assertIsNone(doc.completed_by)
        self.assertIn("[REOPENED (Completed -> Open)", doc.notes)
        self.assertTrue(any("REOPENED" in c[2] for c in comments))

    def test_03_admin_workload_sla_aggregation(self):
        _install_frappe_stub(user="manager@example.com", roles=["System Manager"])
        import apps.logistics_wizard.logistics_wizard.exception_engine.operations as ops

        res = ops.get_admin_workload_sla()
        self.assertTrue(res["success"])
        self.assertEqual(res["summary"]["total_open_actions"], 2)
        self.assertEqual(res["summary"]["total_overdue_actions"], 1)
        self.assertEqual(res["summary"]["total_open_exceptions"], 1)
        self.assertEqual(res["summary"]["total_overdue_exceptions"], 1)
        self.assertEqual(res["summary"]["total_critical_exceptions"], 1)
        self.assertEqual(res["workload"][0]["user"], "staff@example.com")
        self.assertEqual(res["workload"][0]["total_overdue"], 2)
        self.assertTrue(all("/desk/trade-case-overview?" in item["deep_link"] for item in res["overdue_items"]))


if __name__ == "__main__":
    unittest.main()
