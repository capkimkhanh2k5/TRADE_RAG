"""Regression for findings reproduced in the isolated real UAT."""
import types
import unittest
from unittest.mock import Mock, patch

from logistics_wizard.doctype.trade_warehouse_receipt import trade_warehouse_receipt as controller
from logistics_wizard.warehouse_engine import purchase_receipt as integration


class TestM5RuntimeFindings(unittest.TestCase):
    def actor_doc(self, **changes):
        values = dict(name="WH", trade_case="CASE", trade_type="Import", purchase_receipt=None,
                      expected_qty=10, received_qty=8, damaged_qty=2, container_seal_intact=1,
                      receiving_status="DISCREPANCY", inspected_by="original@uat.test", inspected_at="2026-12-03 01:00:00")
        old = types.SimpleNamespace(get=lambda key, default=None: values.get(key, default))
        new_values = dict(values, **changes)
        doc = controller.TradeWarehouseReceipt(new_values)
        doc.get_doc_before_save = lambda: old
        doc.is_new = lambda: False
        return doc

    def test_direct_save_cannot_forge_inspector(self):
        doc = self.actor_doc(inspected_by="forged@uat.test")
        fake = types.SimpleNamespace(db=object(), session=types.SimpleNamespace(user="warehouse@uat.test"), has_permission=Mock(return_value=True))
        with patch.object(controller, "frappe", fake):
            doc.validate()
        self.assertEqual(doc.inspected_by, "warehouse@uat.test")

    def test_direct_save_cannot_forge_inspection_timestamp(self):
        doc = self.actor_doc(inspected_at="1900-01-01 00:00:00")
        fake = types.SimpleNamespace(db=object(), session=types.SimpleNamespace(user="warehouse@uat.test"), has_permission=Mock(return_value=True))
        with patch.object(controller, "frappe", fake):
            doc.validate()
        self.assertEqual(doc.inspected_by, "warehouse@uat.test")
        self.assertNotEqual(doc.inspected_at, "1900-01-01 00:00:00")

    def test_no_inspection_change_preserves_original_actor(self):
        doc = self.actor_doc()
        fake = types.SimpleNamespace(db=object(), session=types.SimpleNamespace(user="other@uat.test"), has_permission=Mock(return_value=True))
        with patch.object(controller, "frappe", fake):
            doc.validate()
        self.assertEqual(doc.inspected_by, "original@uat.test")

    def test_inspection_timestamp_uses_frappe_site_clock(self):
        doc = self.actor_doc(inspected_by="forged@uat.test")
        fake = types.SimpleNamespace(db=object(), session=types.SimpleNamespace(user="warehouse@uat.test"), has_permission=Mock(return_value=True))
        with patch.object(controller, "frappe", fake), patch.object(controller, "_erp_now", return_value="2026-12-03 12:45:00", create=True):
            doc.validate()
        self.assertEqual(doc.inspected_at, "2026-12-03 12:45:00")

    def test_concurrent_snapshot_error_returns_refresh_guidance_without_internal_retry(self):
        class SnapshotError(Exception): pass
        fake = types.SimpleNamespace(QueryDeadlockError=SnapshotError, whitelist=lambda **kwargs: lambda fn: fn,
                                     throw=Mock(side_effect=lambda message: (_ for _ in ()).throw(ValueError(message))))
        with patch.object(integration, "frappe", fake), patch.object(integration, "_context", side_effect=SnapshotError("snapshot")) as context:
            with self.assertRaisesRegex(ValueError, "concurrently.*refresh"):
                integration.create_purchase_receipt_draft("WH")
        context.assert_called_once()

    def test_permission_error_is_not_mislabeled_as_concurrent_change(self):
        with patch.object(integration, "_context", side_effect=PermissionError("denied")):
            with self.assertRaisesRegex(PermissionError, "denied"):
                integration.create_purchase_receipt_draft("WH")


if __name__ == "__main__":
    unittest.main()
