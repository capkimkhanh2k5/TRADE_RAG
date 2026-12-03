"""Regression tests for the three approved Phase 1 fixes (no live Frappe/DB)."""

import os
import sys
import types
import unittest
from unittest.mock import MagicMock, Mock, patch

APP_ROOT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "apps", "logistics_wizard")
if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)

from logistics_wizard import api as _standalone_api
from logistics_wizard.costing_engine import allocation_engine as allocation
from logistics_wizard.exception_engine import api as exceptions
from logistics_wizard.exception_engine import rule_evaluator as rules
from logistics_wizard.master_config import DEFAULT_TRADE_THRESHOLDS


class TestReceiptExtractionV16(unittest.TestCase):
    BASE_FIELDS = {
        "name", "parent", "item_code", "item_name", "description",
        "qty", "rate", "amount", "base_amount",
    }
    OPTIONAL_FIELDS = {"net_weight", "weight_per_unit", "total_weight", "volume", "cbm"}

    def fake_frappe(self, rows, optional=(), error=None):
        columns = self.BASE_FIELDS | set(optional)

        def query(doctype, filters, fields):
            missing = set(fields) - columns
            if missing:
                raise RuntimeError("1054 Unknown column: " + ", ".join(sorted(missing)))
            if error:
                raise error
            return [{key: value for key, value in row.items() if key in fields} for row in rows]

        return types.SimpleNamespace(
            db=types.SimpleNamespace(has_column=Mock(side_effect=lambda dt, field: field in columns)),
            get_all=Mock(side_effect=query),
        )

    def extract(self, doctype, fake):
        sheet = {"document_links": [{"document_type": doctype, "document_name": "RECEIPT-1", "is_active": 1}]}
        with patch.object(allocation, "frappe", fake):
            return allocation.extract_receipt_items(sheet)

    def assert_v16_extraction(self, doctype):
        row = {
            "name": "ROW-1", "parent": "RECEIPT-1", "item_code": "REAL-ITEM",
            "qty": 10, "base_amount": 200, "weight_per_unit": 2, "total_weight": 20,
        }
        fake = self.fake_frappe([row], optional={"weight_per_unit", "total_weight"})
        result = self.extract(doctype, fake)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["receipt_document_type"], doctype)
        self.assertEqual(result[0]["receipt_document"], "RECEIPT-1")
        self.assertEqual(result[0]["purchase_receipt_item"], "ROW-1")
        self.assertEqual(result[0]["qty"], 10)
        self.assertEqual(result[0]["total_weight"], 20)
        self.assertNotIn("net_weight", fake.get_all.call_args.kwargs["fields"])

    def test_purchase_receipt_item_without_net_weight(self):
        self.assert_v16_extraction("Purchase Receipt")

    def test_purchase_invoice_item_without_net_weight(self):
        self.assert_v16_extraction("Purchase Invoice")

    def test_all_optional_fields_are_checked_and_absence_is_not_fabricated(self):
        fake = self.fake_frappe([{"name": "ROW-1", "qty": 3, "base_amount": 90}])
        result = self.extract("Purchase Receipt", fake)
        self.assertEqual(len(result), 1)
        self.assertEqual(set(fake.get_all.call_args.kwargs["fields"]), self.BASE_FIELDS)
        self.assertTrue(self.OPTIONAL_FIELDS.isdisjoint(result[0]))

    def test_existing_optional_fields_keep_their_real_values(self):
        row = {"name": "ROW-1", "net_weight": 7, "weight_per_unit": 2,
               "total_weight": 8, "volume": 0.32, "cbm": 0.31}
        fake = self.fake_frappe([row], optional=self.OPTIONAL_FIELDS)
        result = self.extract("Purchase Receipt", fake)
        for field in self.OPTIONAL_FIELDS:
            self.assertEqual(result[0][field], row[field])

    def test_successful_empty_query_is_empty_and_does_not_use_mock_harness(self):
        fake = self.fake_frappe([], optional=self.OPTIONAL_FIELDS)
        harness = Mock()
        harness.get.return_value = None
        with patch.object(sys.modules["__main__"], "StandaloneHarness", harness, create=True):
            self.assertEqual(self.extract("Purchase Receipt", fake), [])
        harness.get.assert_not_called()

    def test_query_failure_is_distinct_from_empty_and_never_uses_mock_harness(self):
        original = RuntimeError("database read denied")
        fake = self.fake_frappe([], optional=self.OPTIONAL_FIELDS, error=original)
        harness = Mock()
        harness.get.return_value = None
        with patch.object(sys.modules["__main__"], "StandaloneHarness", harness, create=True):
            with self.assertRaisesRegex(RuntimeError, "Purchase Receipt Item.*RECEIPT-1") as caught:
                self.extract("Purchase Receipt", fake)
        self.assertIs(caught.exception.__cause__, original)
        harness.get.assert_not_called()

    def test_failed_second_receipt_does_not_return_partial_results(self):
        fake = self.fake_frappe([], optional=self.OPTIONAL_FIELDS)
        fake.get_all.side_effect = [[{"name": "ROW-1", "qty": 1}], RuntimeError("connection lost")]
        sheet = {"document_links": [
            {"document_type": "Purchase Receipt", "document_name": "PR-1"},
            {"document_type": "Purchase Invoice", "document_name": "PI-2"},
        ]}
        with patch.object(allocation, "frappe", fake):
            with self.assertRaisesRegex(RuntimeError, "Purchase Invoice Item.*PI-2"):
                allocation.extract_receipt_items(sheet)

    def test_inactive_and_unsupported_links_do_not_query(self):
        fake = self.fake_frappe([])
        sheet = {"document_links": [
            {"document_type": "Purchase Receipt", "document_name": "PR-1", "is_active": 0},
            {"document_type": "Sales Order", "document_name": "SO-1"},
        ]}
        with patch.object(allocation, "frappe", fake):
            self.assertEqual(allocation.extract_receipt_items(sheet), [])
        fake.get_all.assert_not_called()


class TestCanonicalExceptionThresholds(unittest.TestCase):
    def evaluate(self, signals, thresholds=None, config=None):
        base = dict(DEFAULT_TRADE_THRESHOLDS) if config is None else config
        with patch.object(rules, "get_trade_thresholds", return_value=base):
            result = rules.evaluate_8_exception_rules("CASE-1", signals, as_of_date="2026-12-03", thresholds=thresholds)
        return {row["rule_code"]: row for row in result}

    def test_canonical_eta_thresholds_from_master_config_at_boundaries(self):
        config = dict(DEFAULT_TRADE_THRESHOLDS, eta_warning_days=4, eta_critical_days=8)
        code = "RULE_01_ETA_DELAY"
        for days, severity in [(3, None), (4, "High"), (7, "High"), (8, "Critical")]:
            with self.subTest(days=days):
                result = self.evaluate({"shipment": {"delay_days": days}}, config=config)
                self.assertEqual(result.get(code, {}).get("severity"), severity)

    def test_canonical_cost_warning_threshold_from_master_config(self):
        config = dict(DEFAULT_TRADE_THRESHOLDS, cost_variance_warning_pct=20, cost_variance_critical_pct=40)
        code = "RULE_04_COST_VARIANCE"
        for variance, severity in [(19, None), (20, "Warning"), (39, "Warning"), (40, "Critical")]:
            with self.subTest(variance=variance):
                result = self.evaluate({"cost": {"variance_pct": variance}}, config=config)
                self.assertEqual(result.get(code, {}).get("severity"), severity)

    def test_canonical_stale_threshold_from_master_config(self):
        config = dict(DEFAULT_TRADE_THRESHOLDS, stale_threshold_hours=72)
        for hours, triggered in [(71, False), (72, True)]:
            with self.subTest(hours=hours):
                result = self.evaluate({"shipment": {"status": "In Transit", "stale_hours": hours}}, config=config)
                self.assertEqual("RULE_05_STALE_TRACKING" in result, triggered)

    def test_explicit_canonical_thresholds_override_base_config(self):
        result = self.evaluate(
            {"shipment": {"delay_days": 3, "status": "In Transit", "stale_hours": 70}, "cost": {"variance_pct": 10}},
            thresholds={"eta_warning_days": 4, "eta_critical_days": 8,
                        "cost_variance_warning_pct": 20, "stale_threshold_hours": 72},
        )
        self.assertEqual(result, {})

    def test_legacy_explicit_aliases_still_override_canonical_base_defaults(self):
        result = self.evaluate(
            {"shipment": {"delay_days": 3, "status": "In Transit", "stale_hours": 70}, "cost": {"variance_pct": 10}},
            thresholds={"delay_warning_days": 4, "delay_critical_days": 8,
                        "cost_variance_warn_pct": 20, "tracking_stale_hours": 72},
        )
        self.assertEqual(result, {})

    def test_canonical_keys_win_conflicting_aliases_in_the_same_override(self):
        result = self.evaluate(
            {"shipment": {"delay_days": 3, "status": "In Transit", "stale_hours": 70}, "cost": {"variance_pct": 10}},
            thresholds={"eta_warning_days": 4, "delay_warning_days": 1,
                        "eta_critical_days": 8, "delay_critical_days": 2,
                        "cost_variance_warning_pct": 20, "cost_variance_warn_pct": 1,
                        "stale_threshold_hours": 72, "tracking_stale_hours": 1},
        )
        self.assertEqual(result, {})

    def test_legacy_only_config_provider_remains_compatible(self):
        result = self.evaluate({"shipment": {"delay_days": 6}}, config={"delay_warning_days": 4, "delay_critical_days": 5})
        self.assertEqual(result["RULE_01_ETA_DELAY"]["severity"], "Critical")

    def test_threshold_inputs_are_not_mutated(self):
        config = dict(DEFAULT_TRADE_THRESHOLDS)
        override = {"delay_warning_days": 4}
        self.evaluate({}, thresholds=override, config=config)
        self.assertEqual(config, DEFAULT_TRADE_THRESHOLDS)
        self.assertEqual(override, {"delay_warning_days": 4})

    def test_default_threshold_values_and_comparisons_stay_unchanged(self):
        result = self.evaluate({"shipment": {"delay_days": 3, "stale_hours": 48, "status": "In Transit"},
                                "cost": {"variance_pct": 15}})
        self.assertEqual(result["RULE_01_ETA_DELAY"]["severity"], "Critical")
        self.assertEqual(result["RULE_04_COST_VARIANCE"]["severity"], "Critical")
        self.assertEqual(result["RULE_05_STALE_TRACKING"]["severity"], "Warning")


class TestExceptionDryRun(unittest.TestCase):
    RESPONSE_KEYS = {"success", "case_id", "triggered_rules", "triggered_count", "created_count",
                     "updated_count", "created_exceptions", "open_exceptions_count", "health"}

    def test_dry_run_has_no_database_exception_action_or_health_writes(self):
        fake = MagicMock()
        fake.db.exists.return_value = True
        existing = [{"name": "EXISTING-1", "status": "Open", "severity": "Critical"}]
        signals = {"shipment": {"delay_days": 2}}
        original_sync = exceptions.sync_trade_case_exception_and_health
        with patch.object(exceptions, "frappe", fake), \
             patch.object(exceptions, "is_frappe_db_ready", return_value=True), \
             patch.object(exceptions, "_collect_live_signals", return_value=signals) as collect, \
             patch.object(exceptions, "_fetch_case_exceptions", return_value=existing), \
             patch.object(exceptions, "raise_exception_from_rule") as raise_rule, \
             patch.object(exceptions, "create_action_item") as action, \
             patch.object(exceptions, "sync_trade_case_exception_and_health", wraps=original_sync) as sync:
            result = exceptions.evaluate_case_exceptions("CASE-1", auto_create=False, as_of_date="2026-12-03")
        collect.assert_called_once_with("CASE-1", as_of_date="2026-12-03")
        self.assertEqual(set(result), self.RESPONSE_KEYS)
        self.assertEqual(result["created_count"], 0)
        self.assertEqual(result["updated_count"], 0)
        self.assertEqual(result["created_exceptions"], [])
        self.assertEqual(result["open_exceptions_count"], 1)
        self.assertEqual(result["health"]["status"], "Critical")
        self.assertIn("RULE_01_ETA_DELAY", result["triggered_rules"])
        raise_rule.assert_not_called()
        action.assert_not_called()
        fake.db.set_value.assert_not_called()
        fake.db.sql.assert_not_called()
        fake.db.commit.assert_not_called()
        fake.get_doc.assert_not_called()
        fake.new_doc.assert_not_called()
        sync.assert_not_called()

    def test_dry_run_with_explicit_signals_is_pure_and_keeps_response_shape(self):
        with patch.object(exceptions, "_fetch_case_exceptions", return_value=[]), \
             patch.object(exceptions, "_collect_live_signals") as collect, \
             patch.object(exceptions, "raise_exception_from_rule") as raise_rule, \
             patch.object(exceptions, "sync_trade_case_exception_and_health") as sync:
            result = exceptions.evaluate_case_exceptions("CASE-1", signals={"cost": {"variance_pct": 6}},
                                                        auto_create=False, as_of_date="2026-12-03")
        collect.assert_not_called()
        raise_rule.assert_not_called()
        sync.assert_not_called()
        self.assertEqual(set(result), self.RESPONSE_KEYS)
        self.assertEqual(result["health"]["status"], "Attention")

    def test_default_persist_mode_still_creates_and_syncs(self):
        with patch.object(exceptions, "_fetch_case_exceptions", return_value=[]), \
             patch.object(exceptions, "raise_exception_from_rule", return_value={"success": True, "created": True, "name": "EXC-1"}) as raise_rule, \
             patch.object(exceptions, "sync_trade_case_exception_and_health") as sync:
            result = exceptions.evaluate_case_exceptions("CASE-1", signals={"shipment": {"delay_days": 2}},
                                                        as_of_date="2026-12-03")
        raise_rule.assert_called_once()
        sync.assert_called_once_with("CASE-1", health_override=result["health"]["status"])
        self.assertEqual(result["created_count"], 1)
        self.assertEqual(result["created_exceptions"], ["EXC-1"])


if __name__ == "__main__":
    unittest.main()
