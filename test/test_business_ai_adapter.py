"""Tests for M4–M6 Business AI Frappe adapter, RBAC/evidence filtering, scoped signature, and zero session pollution."""

from __future__ import annotations

import importlib
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = ROOT / "apps" / "logistics_wizard"
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))


def _make_fake_frappe():
    fake_frappe = types.ModuleType("frappe")
    fake_frappe.PermissionError = type("PermissionError", (Exception,), {})
    fake_frappe.session = types.SimpleNamespace(user="manager@example.com")

    class MemCache(dict):
        def get_value(self, key):
            return self.get(key)

        def set_value(self, key, val, expires_in_sec=None):
            self[key] = val

    fake_frappe.cache = MemCache()
    fake_frappe.db = MagicMock()
    fake_frappe.db.exists.return_value = True
    fake_frappe.has_permission = MagicMock(return_value=True)
    fake_frappe.get_list = MagicMock(return_value=[])
    fake_frappe.get_meta = MagicMock(
        return_value=types.SimpleNamespace(
            get_field=lambda fn: types.SimpleNamespace(options="Warehouse\nLogistics\n\nAccounting\n")
        )
    )

    def _throw(msg, exc=None):
        raise (exc or ValueError)(msg)

    fake_frappe.throw = _throw
    fake_frappe.whitelist = lambda *a, **kw: (lambda fn: fn)
    fake_frappe.publish_realtime = MagicMock()

    fake_utils = types.ModuleType("frappe.utils")
    fake_utils.now_datetime = lambda: "2026-12-06 17:00:00"
    fake_frappe.utils = fake_utils
    return fake_frappe, fake_utils


class TestBusinessAiAdapter(unittest.TestCase):
    def _base_facts(self, status="Active"):
        return {
            "case_id": "IMP-2026-0009",
            "status": status,
            "trade_type": "Import",
            "allowed_departments": ["Warehouse", "Logistics", "Accounting"],
            "available_allocation_rules": ["By Value"],
            "costing": {
                "cost_sheet_name": "TCS-0009",
                "currency": "USD",
                "base_currency": "VND",
                "estimated_cost": 1000.0,
                "actual_cost": 1150.0,
                "variance_amount": 150.0,
                "lcv_id": None,
                "lcv_docstatus": None,
                "stock_cost_effective": False,
                "cost_items": [{"name": "CI-1", "cost_type": "Freight", "status": "Verified", "estimated_cost": 1000, "actual_cost": 1150, "invoice_number": "INV-1"}],
                "items_to_allocate": [{"item_code": "ITM-1", "qty": 10, "base_amount": 10000, "weight": 0, "volume": 0}],
            },
            "warehouse": {
                "receipt_name": "TWHR-0009",
                "receiving_status": "DISCREPANCY",
                "expected_qty": 1000,
                "received_qty": 985,
                "damaged_qty": 10,
                "missing_qty": 15,
                "discrepancy_alert": True,
                "discrepancy_resolved": False,
                "purchase_receipt": "PR-0009",
                "stock_receipt_effective": False,
                "po_status": "To Receive and Bill",
            },
            "exceptions": {
                "items": [
                    {
                        "id": "EXC-0009",
                        "status": "Open",
                        "can_write": True,
                        "action_progress": {"completed": 0, "total": 2},
                        "resolution_blockers": ["Chưa hoàn thành công việc"],
                        "responsibilities": [
                            {"label": "Trưởng kho", "action_title": "Trưởng kho: Xử lý chênh lệch nhập kho"},
                            {"label": "Phụ trách bảo hiểm", "action_title": "Phụ trách bảo hiểm: Xử lý chênh lệch nhập kho"},
                        ],
                    }
                ]
            },
            "next_steps": [
                {"id": "cost-sheet", "label": "Mở Cost Sheet", "kind": "form", "doctype": "Trade Cost Sheet", "name": "TCS-0009", "reason": "", "blocked": False},
                {"id": "exceptions", "label": "Xem sự cố", "kind": "section", "section": "tc-exceptions-body", "reason": "", "blocked": False},
            ],
        }

    def test_finish_filters_hallucinated_proposals_and_blocks_closed_case(self):
        fake_frappe, fake_utils = _make_fake_frappe()
        fake_frappe.get_doc = MagicMock(return_value=types.SimpleNamespace(doctype="Trade Cost Sheet", name="TCS-0009"))

        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import logistics_wizard.copilot_engine.business_tasks as bt

            importlib.reload(bt)
            facts = self._base_facts(status="Active")
            # Test cost task filtering hallucinated Weight rule and script tags
            cost_resp = {
                "ok": True,
                "analysis_html": "<h3>Phân tích</h3><script>alert(1)</script><p>Đạt chuẩn</p>",
                "allocation_options": [
                    {"rule": "By Value", "reason": "Hợp lệ"},
                    {"rule": "By Weight", "reason": "Bịa thêm"},
                ],
                "handling_draft": "Should be ignored for cost",
                "work_items": [{"exception_id": "EXC-0009", "department": "Warehouse", "action_title": "Trưởng kho: Xử lý chênh lệch nhập kho"}],
            }
            out = bt.finish(cost_resp, facts, "cost", "TCS-0009")
            self.assertTrue(out["ai_available"])
            self.assertNotIn("<script>", out["answer"])
            ids = [a["id"] for a in out["actions"]]
            self.assertIn("nav:cost-sheet", ids)
            self.assertIn("preview:By Value", ids)
            self.assertNotIn("preview:By Weight", ids)
            self.assertNotIn("handling-draft", ids)
            self.assertFalse(any(i.startswith("work:") for i in ids))

            # Test exception task filtering bad department, fake exception_id, and invented action_title
            exc_resp = {
                "ok": True,
                "analysis_html": "<h3>Sự cố</h3><p>Chi tiết</p>",
                "work_items": [
                    {"exception_id": "EXC-0009", "department": "Warehouse", "action_title": "Trưởng kho: Xử lý chênh lệch nhập kho", "notes": "Kiểm đếm", "priority": "High"},
                    {"exception_id": "EXC-0009", "department": "FakeDept", "action_title": "Trưởng kho: Xử lý chênh lệch nhập kho"},
                    {"exception_id": "EXC-FAKE", "department": "Warehouse", "action_title": "Trưởng kho: Xử lý chênh lệch nhập kho"},
                    {"exception_id": "EXC-0009", "department": "Warehouse", "action_title": "Invented Title"},
                ],
            }
            out_exc = bt.finish(exc_resp, facts, "exception", "EXC-0009")
            work_actions = [a for a in out_exc["actions"] if a["kind"] == "assignment"]
            self.assertEqual(len(work_actions), 1)
            self.assertEqual(work_actions[0]["action_title"], "Trưởng kho: Xử lý chênh lệch nhập kho")

            # Closed case strips all mutation proposals
            closed_facts = self._base_facts(status="Closed")
            out_closed = bt.finish(exc_resp, closed_facts, "exception")
            self.assertTrue(all(a["id"].startswith("nav:") for a in out_closed["actions"]))

    def test_scoped_signature_ignores_unrelated_changes_and_blocks_in_scope_drift(self):
        fake_frappe, fake_utils = _make_fake_frappe()
        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import logistics_wizard.copilot_engine.business_tasks as bt

            importlib.reload(bt)
            f1 = self._base_facts()
            f2 = self._base_facts()
            # Unrelated change outside costing scope
            f2["warehouse"]["received_qty"] = 999
            f2["summary"] = {"delay_days": 5}
            self.assertEqual(bt.scoped_signature(f1, "cost", "TCS-0009"), bt.scoped_signature(f2, "cost", "TCS-0009"))

            # In-scope costing change invalidates signature
            f3 = self._base_facts()
            f3["costing"]["actual_cost"] = 1300.0
            self.assertNotEqual(bt.scoped_signature(f1, "cost", "TCS-0009"), bt.scoped_signature(f3, "cost", "TCS-0009"))

    def test_analyze_and_shim_create_zero_copilot_sessions_and_fallback_when_service_down(self):
        fake_frappe, fake_utils = _make_fake_frappe()
        fake_frappe.get_doc = MagicMock(return_value=types.SimpleNamespace(doctype="Trade Case", name="IMP-2026-0009", check_permission=lambda *a: None))

        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import logistics_wizard.copilot_engine.business_tasks as bt
            import logistics_wizard.copilot_engine.orchestrator as orch

            importlib.reload(bt)
            importlib.reload(orch)
            facts = self._base_facts()
            with patch.object(bt, "context", return_value=(facts, [])) as _ctx, \
                 patch.object(bt, "analyze_business_task", return_value={"ok": False, "error": "connection refused"}) as _svc, \
                 patch("logistics_wizard.copilot_engine.session_store.create_new_session") as mock_create_sess, \
                 patch("logistics_wizard.copilot_engine.session_store.save_turn") as mock_save_turn:
                res = bt.analyze("IMP-2026-0009", "cost", "TCS-0009")
                self.assertTrue(res["success"])
                self.assertFalse(res["business_analysis"]["ai_available"])
                self.assertIn("nav:cost-sheet", [a["id"] for a in res["business_analysis"]["actions"]])
                mock_create_sess.assert_not_called()
                mock_save_turn.assert_not_called()

                # Backward-compat shim via handle_copilot_query also creates 0 sessions
                res_shim = orch.handle_copilot_query(query="", case_id="IMP-2026-0009", business_task="cost", context_document="TCS-0009")
                self.assertTrue(res_shim["success"])
                mock_create_sess.assert_not_called()
                mock_save_turn.assert_not_called()


if __name__ == "__main__":
    unittest.main()
