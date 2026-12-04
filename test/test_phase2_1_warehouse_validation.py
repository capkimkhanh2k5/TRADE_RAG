"""Phase 2.1: warehouse quantity/status invariants, using no live database."""

import copy
import hashlib
import inspect
import os
import sys
import types
import unittest
from unittest.mock import Mock, patch

APP_ROOT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "apps", "logistics_wizard")
if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)

from logistics_wizard import api as _standalone_api
from logistics_wizard.doctype.trade_warehouse_receipt import trade_warehouse_receipt as controller
from logistics_wizard.warehouse_engine import api as warehouse
from logistics_wizard.exception_engine import api as exceptions

for module in (controller, warehouse):
    print("M5_SOURCE", module.__spec__.origin,
          "sha256=" + hashlib.sha256(inspect.getsource(module).encode("utf-8")).hexdigest(), flush=True)


class TestWarehouseInspectionValidation(unittest.TestCase):
    def setUp(self):
        warehouse.in_memory_warehouse_store.reset()
        exceptions.in_memory_exception_store.reset()
        exceptions.in_memory_action_store.reset()
        self.db_patch = patch.object(warehouse, "is_frappe_db_ready", return_value=False)
        self.db_patch.start()
        self.addCleanup(self.db_patch.stop)

    def tearDown(self):
        warehouse.in_memory_warehouse_store.reset()
        exceptions.in_memory_exception_store.reset()
        exceptions.in_memory_action_store.reset()

    def receipt(self, **overrides):
        values = dict(name="WH-TEST", trade_case="CASE-TEST", receiving_status="INSPECTING",
                      expected_qty=1000, received_qty=1000, damaged_qty=0, container_seal_intact=1)
        values.update(overrides)
        return controller.TradeWarehouseReceipt(values)

    def plan(self, expected=1000):
        result = warehouse.schedule_warehouse_receiving(
            "CASE-TEST", "Existing warehouse", expected_arrival="2026-12-03", expected_qty=expected)
        self.assertTrue(result["success"])
        return result["name"]

    def test_controller_and_api_are_loaded_from_the_same_worktree_as_tests(self):
        for module in (controller, warehouse):
            self.assertTrue(os.path.normpath(module.__file__).startswith(os.path.normpath(APP_ROOT) + os.sep))

    def test_clean_receiving_1000_1000(self):
        doc = self.receipt()
        doc.validate()
        self.assertEqual(doc.missing_qty, 0)
        self.assertEqual(doc.discrepancy_alert, 0)
        self.assertEqual(doc.discrepancy_details, "")

    def test_shortage_and_damage_1000_985_10(self):
        result = warehouse.record_warehouse_inspection(self.plan(), 985, damaged_qty=10)
        self.assertTrue(result["success"])
        self.assertEqual(result["receiving_status"], "DISCREPANCY")
        self.assertEqual(result["missing_qty"], 15)
        self.assertEqual(result.get("accepted_qty"), 975)
        self.assertEqual(result.get("excess_qty"), 0)
        self.assertIn("Missing: 15", result["discrepancy_details"])
        self.assertIn("Damaged: 10", result["discrepancy_details"])

    def test_excess_1000_1100_is_discrepancy_not_completed(self):
        result = warehouse.record_warehouse_inspection(self.plan(), 1100)
        self.assertTrue(result["success"])
        self.assertTrue(result["discrepancy_alert"])
        self.assertEqual(result["receiving_status"], "DISCREPANCY")
        self.assertEqual(result.get("accepted_qty"), 1100)
        self.assertEqual(result["missing_qty"], 0)
        self.assertEqual(result.get("excess_qty"), 100)
        self.assertIn("Excess: 100", result["discrepancy_details"])

    def test_full_quantity_with_damage_1000_1000_20(self):
        result = warehouse.record_warehouse_inspection(self.plan(), 1000, damaged_qty=20)
        self.assertTrue(result["success"])
        self.assertEqual(result.get("accepted_qty"), 980)
        self.assertEqual(result["missing_qty"], 0)
        self.assertEqual(result["receiving_status"], "DISCREPANCY")

    def test_counted_zero_is_a_full_shortage_and_summary_preserves_zero(self):
        result = warehouse.record_warehouse_inspection(self.plan(), 0)
        self.assertTrue(result["success"])
        self.assertEqual(result["received_qty"], 0)
        self.assertEqual(result["missing_qty"], 1000)
        self.assertEqual(result.get("accepted_qty"), 0)
        self.assertEqual(result["receiving_status"], "DISCREPANCY")
        self.assertEqual(warehouse.get_case_warehouse_status("CASE-TEST")["received_qty"], 0)

    def test_zero_received_with_damage_is_rejected(self):
        with self.assertRaises(Exception):
            self.receipt(received_qty=0, damaged_qty=10).validate()

    def test_damage_larger_than_received_is_rejected(self):
        with self.assertRaises(Exception):
            self.receipt(received_qty=5, damaged_qty=6).validate()

    def test_controller_rejects_nonfinite_negative_and_invalid_quantities(self):
        invalid = [-1, float("nan"), float("inf"), -float("inf"), "NaN", "Infinity",
                   "not a number", "", " ", None, [], {}, True]
        for field in ("expected_qty", "received_qty", "damaged_qty"):
            for value in invalid:
                with self.subTest(field=field, value=repr(value)):
                    with self.assertRaises(Exception):
                        self.receipt(**{field: value}).validate()

    def test_valid_decimal_quantities_and_numeric_strings(self):
        result = warehouse.record_warehouse_inspection(self.plan(expected=10.125), "9.875", damaged_qty="0.125")
        self.assertTrue(result["success"])
        self.assertEqual(result["missing_qty"], 0.25)
        self.assertEqual(result.get("accepted_qty"), 9.75)
        self.assertEqual(result.get("excess_qty"), 0)

    def test_sub_milliquantity_shortage_is_not_rounded_away(self):
        doc = self.receipt(expected_qty=1.0004, received_qty=1)
        doc.validate()
        self.assertGreater(doc.missing_qty, 0)
        self.assertAlmostEqual(doc.missing_qty, 0.0004)
        self.assertEqual(doc.receiving_status, "DISCREPANCY")

    def test_broken_seal_with_matching_quantities(self):
        result = warehouse.record_warehouse_inspection(self.plan(), 1000, container_seal_intact=0)
        self.assertTrue(result["success"])
        self.assertEqual(result["receiving_status"], "DISCREPANCY")
        self.assertIn("Seal Broken", result["discrepancy_details"])

    def test_combined_shortage_damage_and_seal_reports_every_cause(self):
        doc = self.receipt(received_qty=985, damaged_qty=10, container_seal_intact=0)
        doc.validate()
        for reason in ("Missing: 15", "Damaged: 10", "Seal Broken"):
            self.assertIn(reason, doc.discrepancy_details)

    def test_combined_excess_damage_and_seal_reports_every_cause(self):
        doc = self.receipt(received_qty=1100, damaged_qty=20, container_seal_intact=0)
        doc.validate()
        for reason in ("Excess: 100", "Damaged: 20", "Seal Broken"):
            self.assertIn(reason, doc.discrepancy_details)

    def test_uncounted_plan_with_none_or_default_zero_has_no_shortage(self):
        for status in ("NOT READY", "SCHEDULED", "IN PROGRESS"):
            for quantity in (None, 0):
                with self.subTest(status=status, quantity=quantity):
                    doc = self.receipt(receiving_status=status, received_qty=quantity)
                    doc.validate()
                    self.assertEqual(doc.missing_qty, 0)
                    self.assertEqual(doc.discrepancy_alert, 0)
                    self.assertFalse(getattr(doc, "inspected_at", None))
                    warehouse.in_memory_warehouse_store.save(doc.as_dict())
                    self.assertIsNone(warehouse.get_case_warehouse_status("CASE-TEST")["received_qty"])

    def test_counted_states_require_an_explicit_received_quantity(self):
        for status in ("INSPECTING", "DISCREPANCY", "COMPLETED"):
            with self.subTest(status=status):
                with self.assertRaises(Exception):
                    self.receipt(receiving_status=status, received_qty=None).validate()

    def test_inspection_timestamp_preserves_zero_count_even_if_status_is_scheduled(self):
        doc = self.receipt(receiving_status="SCHEDULED", received_qty=0, inspected_at="2026-12-03 10:00:00")
        doc.validate()
        self.assertEqual(doc.missing_qty, 1000)
        self.assertEqual(doc.receiving_status, "DISCREPANCY")

    def test_summary_distinguishes_a_recorded_clean_zero_from_an_uncounted_default_zero(self):
        doc = self.receipt(expected_qty=0, received_qty=0, receiving_status="SCHEDULED",
                           inspected_at="2026-12-03 10:00:00")
        doc.validate()
        warehouse.in_memory_warehouse_store.save(doc.as_dict())
        summary = warehouse.get_case_warehouse_status("CASE-TEST")
        self.assertEqual(summary["received_qty"], 0)
        self.assertFalse(summary["discrepancy_alert"])

    def test_direct_completed_save_with_discrepancy_is_normalized_to_discrepancy(self):
        cases = [dict(received_qty=985), dict(received_qty=1100), dict(damaged_qty=10), dict(container_seal_intact=0)]
        for values in cases:
            with self.subTest(values=values):
                doc = self.receipt(receiving_status="COMPLETED", **values)
                doc.validate()
                self.assertEqual(doc.receiving_status, "DISCREPANCY")
                self.assertEqual(doc.discrepancy_alert, 1)

    def test_clean_inspection_finalize_true_and_false_without_purchase_receipt(self):
        for finalize, status in ((False, "INSPECTING"), (True, "COMPLETED")):
            with self.subTest(finalize=finalize):
                warehouse.in_memory_warehouse_store.reset()
                result = warehouse.record_warehouse_inspection(self.plan(), 1000, finalize_if_clean=finalize)
                self.assertTrue(result["success"])
                self.assertEqual(result["receiving_status"], status)
                self.assertEqual(result.get("accepted_qty"), 1000)
                self.assertEqual(result.get("excess_qty"), 0)

    def test_invalid_api_quantities_return_error_without_mutating_receipt_or_exception(self):
        for field in ("received_qty", "damaged_qty"):
            for value in (-1, float("nan"), float("inf"), "bad", "", None, True):
                with self.subTest(field=field, value=repr(value)):
                    warehouse.in_memory_warehouse_store.reset()
                    exceptions.in_memory_exception_store.reset()
                    name = self.plan()
                    original = copy.deepcopy(warehouse.in_memory_warehouse_store.get(name))
                    args = dict(received_qty=1000, damaged_qty=0)
                    args[field] = value
                    try:
                        result = warehouse.record_warehouse_inspection(name, **args)
                    except Exception as exc:
                        self.fail("API escaped its validation response: " + str(exc))
                    self.assertFalse(result["success"])
                    self.assertTrue(result.get("error"))
                    self.assertEqual(warehouse.in_memory_warehouse_store.get(name), original)
                    self.assertEqual(exceptions.in_memory_exception_store.exceptions, {})

    def test_schedule_rejects_invalid_expected_quantity_without_creating_a_record(self):
        for value in (-1, float("nan"), float("inf"), "", None, True):
            with self.subTest(value=repr(value)):
                result = warehouse.schedule_warehouse_receiving("CASE-TEST", "Existing warehouse", expected_qty=value)
                self.assertFalse(result["success"])
                self.assertEqual(warehouse.in_memory_warehouse_store.receipts, {})

    def test_invalid_expected_quantity_is_not_saved_by_inspection_api(self):
        name = self.plan()
        warehouse.in_memory_warehouse_store.get(name)["expected_qty"] = "bad"
        before = copy.deepcopy(warehouse.in_memory_warehouse_store.get(name))
        result = warehouse.record_warehouse_inspection(name, 1000)
        self.assertFalse(result["success"])
        self.assertEqual(warehouse.in_memory_warehouse_store.get(name), before)

    def test_repeated_discrepancy_uses_existing_rule_without_duplicate_or_auto_close(self):
        name = self.plan()
        for received in (1100, 1110, 1120):
            result = warehouse.record_warehouse_inspection(name, received)
            self.assertTrue(result["success"])
            self.assertEqual(result["receiving_status"], "DISCREPANCY")
        rows = list(exceptions.in_memory_exception_store.exceptions.values())
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["rule_code"], "RULE_08_WAREHOUSE_DISCREPANCY")
        self.assertEqual(row["severity"], "High")
        self.assertEqual(row["status"], "Open")
        self.assertIn("Excess: 120", row["description"])
        warehouse.record_warehouse_inspection(name, 1000)
        self.assertEqual(len(exceptions.in_memory_exception_store.exceptions), 1)
        self.assertEqual(exceptions.in_memory_exception_store.get(row["name"])["status"], "Open")

    def test_existing_damage_and_seal_severity_policy_is_preserved(self):
        for args in (dict(damaged_qty=10), dict(container_seal_intact=0)):
            with self.subTest(args=args):
                exceptions.in_memory_exception_store.reset()
                warehouse.record_warehouse_inspection(self.plan(), 1000, **args)
                self.assertEqual(next(iter(exceptions.in_memory_exception_store.exceptions.values()))["severity"], "Critical")

    def test_direct_save_hooks_reuse_one_exception_and_do_not_auto_resolve_it(self):
        doc = self.receipt(receiving_status="COMPLETED", received_qty=1100)
        for quantity in (1100, 1110):
            doc.received_qty = quantity
            doc.validate()
            doc.on_update()
        rows = list(exceptions.in_memory_exception_store.exceptions.values())
        self.assertEqual(len(rows), 1)
        self.assertEqual(doc.receiving_status, "DISCREPANCY")
        self.assertIn("Excess: 110", rows[0]["description"])
        doc.received_qty = 1000
        doc.validate()
        doc.on_update()
        self.assertEqual(exceptions.in_memory_exception_store.get(rows[0]["name"])["status"], "Open")

    def test_db_backed_api_branch_handles_clean_short_and_zero_counts(self):
        cases = [(1000, 0, False, "INSPECTING", 0), (1000, 0, True, "COMPLETED", 0),
                 (985, 10, True, "DISCREPANCY", 15), (0, 0, True, "DISCREPANCY", 1000)]
        for received, damaged, finalize, expected_status, missing in cases:
            with self.subTest(received=received, damaged=damaged, finalize=finalize):
                doc = self.receipt(receiving_status="SCHEDULED", received_qty=0)

                def save(**kwargs):
                    doc.validate()
                    doc.on_update()

                doc.save = Mock(side_effect=save)
                fake = types.SimpleNamespace(db=types.SimpleNamespace(exists=lambda *args: True), get_doc=Mock(return_value=doc))
                with patch.object(warehouse, "is_frappe_db_ready", return_value=True), patch.object(warehouse, "frappe", fake):
                    result = warehouse.record_warehouse_inspection(doc.name, received, damaged_qty=damaged,
                                                                   finalize_if_clean=finalize)
                self.assertTrue(result["success"])
                self.assertEqual(result["receiving_status"], expected_status)
                self.assertEqual(result["missing_qty"], missing)
                self.assertEqual(result.get("accepted_qty"), received - damaged)

    def test_db_backed_api_branch_runs_controller_validation_before_persisting(self):
        doc = self.receipt(receiving_status="SCHEDULED", received_qty=0)
        states = []

        def save(**kwargs):
            doc.validate()
            states.append(doc.receiving_status)
            doc.on_update()

        doc.save = Mock(side_effect=save)
        fake = types.SimpleNamespace(db=types.SimpleNamespace(exists=lambda *args: True), get_doc=Mock(return_value=doc))
        with patch.object(warehouse, "is_frappe_db_ready", return_value=True), patch.object(warehouse, "frappe", fake):
            result = warehouse.record_warehouse_inspection(doc.name, 1100)
        self.assertTrue(result["success"])
        self.assertEqual(states, ["DISCREPANCY"])
        self.assertEqual(result.get("excess_qty"), 100)

    def test_db_backed_api_branch_rejects_bad_input_before_doc_save(self):
        doc = self.receipt(receiving_status="SCHEDULED", received_qty=0)
        doc.save = Mock()
        fake = types.SimpleNamespace(db=types.SimpleNamespace(exists=lambda *args: True), get_doc=Mock(return_value=doc))
        with patch.object(warehouse, "is_frappe_db_ready", return_value=True), patch.object(warehouse, "frappe", fake):
            try:
                result = warehouse.record_warehouse_inspection(doc.name, 1000, damaged_qty="")
            except Exception as exc:
                self.fail("API escaped its validation response: " + str(exc))
        self.assertFalse(result["success"])
        doc.save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
