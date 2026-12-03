"""M5 HTTP boundary and UI read contracts; isolated doubles, no live ORM."""
import types
import unittest
from unittest.mock import Mock, patch

from test.test_phase2_2_purchase_receipt_integration import Repository, Doc
from logistics_wizard.warehouse_engine import api as warehouse
from logistics_wizard.warehouse_engine import purchase_receipt as integration


class UIDoc(Doc):
    def save(self, **kwargs):
        return super().save()


class UIRepository(Repository):
    def get_value(self, doctype, filters, fieldname="name", **kwargs):
        if isinstance(filters, str):
            return self.docs.get((doctype, filters), {}).get(fieldname)
        values = self.get_all(doctype, filters=filters, pluck=fieldname)
        return values[0] if values else None

    def get_doc(self, doctype, name=None, **kwargs):
        if isinstance(doctype, dict):
            values = dict(doctype)
            values.setdefault("name", "WH-NEW")
            values.setdefault("receiving_status", "NOT READY")
            return UIDoc(repo=self, **values)
        original = super().get_doc(doctype, name, **kwargs)
        return UIDoc(repo=self, **original.as_dict())


class TestWarehouseUIBoundary(unittest.TestCase):
    def setUp(self):
        self.repo = UIRepository()
        self.repo.docs[("Trade Warehouse Receipt", "WH")].update(
            discrepancy_alert=0, missing_qty=0, container_seal_intact=1, space_reserved=1)
        for patcher in (patch.object(warehouse, "frappe", self.repo),
                        patch.object(integration, "frappe", self.repo),
                        patch.object(warehouse, "_FRAPPE_RUNTIME", True, create=True)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_guest_cannot_schedule_inspect_or_read(self):
        self.repo.session.user = "Guest"
        for action in (lambda: warehouse.schedule_warehouse_receiving("CASE", "Warehouse"),
                       lambda: warehouse.record_warehouse_inspection("WH", 10, user="Administrator"),
                       lambda: warehouse.get_case_warehouse_status("CASE")):
            with self.subTest(action=action), self.assertRaises(PermissionError):
                action()
        self.assertEqual(self.repo.writes, [])

    def test_schedule_omitted_fields_preserve_existing_plan(self):
        self.repo.docs[("Trade Warehouse Receipt", "WH")].update(expected_qty=10, space_reserved=0)
        result = warehouse.schedule_warehouse_receiving("CASE", "Warehouse")
        self.assertEqual(result["expected_qty"], 10)
        self.assertFalse(result["space_reserved"])

    def test_schedule_explicit_zero_and_update_are_honoured(self):
        self.repo.docs[("Trade Warehouse Receipt", "WH")].update(expected_qty=10, space_reserved=1)
        zero = warehouse.schedule_warehouse_receiving("CASE", "Warehouse", expected_qty=0, space_reserved=0)
        self.assertEqual(zero["expected_qty"], 0)
        self.assertFalse(zero["space_reserved"])
        updated = warehouse.schedule_warehouse_receiving("CASE", "Warehouse", expected_qty=25, space_reserved=1)
        self.assertEqual(updated["expected_qty"], 25)
        self.assertTrue(updated["space_reserved"])

    def test_missing_session_cannot_fall_back_to_in_memory(self):
        self.repo.session = types.SimpleNamespace(user=None)
        with patch.object(warehouse, "is_frappe_db_ready", return_value=False):
            with self.assertRaises(PermissionError):
                warehouse.record_warehouse_inspection("WH", 10)

    def test_inspection_requires_document_write_permission_even_with_flags(self):
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["flags"] = Doc(ignore_permissions=True)
        self.repo.denied = {("Trade Warehouse Receipt", "write")}
        with self.assertRaises(PermissionError):
            warehouse.record_warehouse_inspection("WH", 10)
        self.assertEqual(self.repo.writes, [])

    def test_inspection_actor_is_session_not_caller_user(self):
        result = warehouse.record_warehouse_inspection("WH", 10, user="Administrator")
        self.assertTrue(result["success"])
        self.assertEqual(self.repo.docs[("Trade Warehouse Receipt", "WH")]["inspected_by"], self.repo.session.user)

    def test_inspection_denies_unreadable_case(self):
        self.repo.denied = {("Trade Case", "read")}
        with self.assertRaises(PermissionError):
            warehouse.record_warehouse_inspection("WH", 10)

    def test_schedule_checks_write_and_case_read(self):
        for permission in (("Trade Warehouse Receipt", "write"), ("Trade Case", "read")):
            with self.subTest(permission=permission):
                self.repo.denied = {permission}
                with self.assertRaises(PermissionError):
                    warehouse.schedule_warehouse_receiving("CASE", "Warehouse", expected_qty=10)
        self.assertEqual(self.repo.writes, [])

    def test_schedule_new_record_checks_create_permission(self):
        del self.repo.docs[("Trade Warehouse Receipt", "WH")]
        self.repo.denied = {("Trade Warehouse Receipt", "create")}
        with self.assertRaises(PermissionError):
            warehouse.schedule_warehouse_receiving("CASE", "Warehouse")

    def test_schedule_does_not_trust_caller_trade_type(self):
        self.repo.docs[("Trade Case", "CASE")]["trade_type"] = "Export"
        with self.assertRaises(ValueError):
            warehouse.schedule_warehouse_receiving("CASE", "Warehouse", trade_type="Import")
        self.assertEqual(self.repo.writes, [])

    def test_summary_requires_case_and_receipt_read(self):
        for permission in (("Trade Case", "read"), ("Trade Warehouse Receipt", "read")):
            with self.subTest(permission=permission):
                self.repo.denied = {permission}
                with self.assertRaises(PermissionError):
                    warehouse.get_case_warehouse_status("CASE")

    def test_summary_redacts_unreadable_pr_name(self):
        self.repo.pr(docstatus=1)
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["purchase_receipt"] = "PR"
        self.repo.denied = {("Purchase Receipt", "read")}
        result = warehouse.get_case_warehouse_status("CASE")
        self.assertIsNone(result["purchase_receipt"])
        self.assertEqual(result["purchase_receipt_verification"], "UNVERIFIED")
        self.assertFalse(result["permissions"]["read_pr"])

    def test_specific_receipt_read_does_not_switch_to_latest_receipt(self):
        self.repo.put("Trade Warehouse Receipt", "WH2", trade_case="CASE", expected_qty=100,
                      received_qty=0, damaged_qty=0, receiving_status="SCHEDULED")
        result = warehouse.get_warehouse_receipt_status("WH")
        self.assertEqual(result["receipt_name"], "WH")
        self.assertEqual(result["received_qty"], 10)
        self.assertEqual(result["accepted_qty"], 10)
        self.assertEqual(result["excess_qty"], 0)
        self.assertEqual(result["purchase_order"], "PO")

    def test_summary_zero_and_uncounted_are_different(self):
        record = self.repo.docs[("Trade Warehouse Receipt", "WH")]
        record.update(received_qty=0, inspected_at=None, receiving_status="SCHEDULED")
        before = warehouse.get_warehouse_receipt_status("WH")
        self.assertIsNone(before["received_qty"])
        self.assertIsNone(before["accepted_qty"])
        record.update(inspected_at="2026-12-03", receiving_status="DISCREPANCY", missing_qty=10)
        after = warehouse.get_warehouse_receipt_status("WH")
        self.assertEqual(after["received_qty"], 0)
        self.assertEqual(after["accepted_qty"], 0)

    def test_summary_refresh_has_no_writes_or_commit(self):
        for _ in range(2):
            warehouse.get_case_warehouse_status("CASE")
            warehouse.get_warehouse_receipt_status("WH")
        self.assertEqual(self.repo.writes, [])
        self.repo.commit.assert_not_called()

    def test_runtime_database_unavailable_does_not_return_demo_summary(self):
        with patch.object(warehouse, "is_frappe_db_ready", return_value=False):
            with self.assertRaises(RuntimeError):
                warehouse.get_case_warehouse_status("CASE")

    def test_whitelist_default_is_authenticated_and_writes_post_only(self):
        self.repo.whitelist = Mock(return_value=lambda fn: fn)
        warehouse._frappe_whitelist(write=True)(lambda: None)
        self.repo.whitelist.assert_called_once_with(methods=["POST"])

    def test_http_false_finalization_value_does_not_complete_inspection(self):
        result = warehouse.record_warehouse_inspection("WH", 10, finalize_if_clean="0")
        self.assertTrue(result["success"])
        self.assertEqual(result["receiving_status"], "INSPECTING")

    def test_schedule_refuses_existing_receipt_with_mismatched_case_type(self):
        self.repo.docs[("Trade Warehouse Receipt", "WH")]["trade_type"] = "Export"
        with self.assertRaises(ValueError):
            warehouse.schedule_warehouse_receiving("CASE", "Warehouse")
        self.assertEqual(self.repo.writes, [])

    def test_runtime_orm_save_error_propagates_for_frappe_transaction_rollback(self):
        original = self.repo.get_doc

        def get_doc(doctype, name=None, **kwargs):
            doc = original(doctype, name, **kwargs)
            if doctype == "Trade Warehouse Receipt":
                doc.save = Mock(side_effect=ValueError("ORM validation failed"))
            return doc

        self.repo.get_doc = get_doc
        with self.assertRaisesRegex(ValueError, "ORM validation failed"):
            warehouse.record_warehouse_inspection("WH", 10)
        self.repo.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
