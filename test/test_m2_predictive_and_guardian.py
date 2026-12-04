import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = ROOT / "apps" / "logistics_wizard"
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from logistics_wizard.exception_engine.rule_evaluator import evaluate_8_exception_rules
from logistics_wizard.predictive_guardian import (
    evaluate_free_time_guardian,
    predict_shipment_delay,
)


class TestM2PredictiveAndGuardian(unittest.TestCase):
    def test_shipment_tracking_schema_has_free_days_fields(self):
        schema_path = APP_ROOT / "logistics_wizard" / "doctype" / "shipment_tracking" / "shipment_tracking.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        fieldnames = {f["fieldname"] for f in schema.get("fields", [])}
        self.assertIn("free_days_dem", fieldnames)
        self.assertIn("free_days_det", fieldnames)

    def test_free_time_guardian_states(self):
        now = datetime(2026, 12, 3, 12, 0, 0, tzinfo=timezone.utc)

        # 1. Not arrived
        r_not_arr = evaluate_free_time_guardian({"name": "ST-1", "ata": None}, now_dt=now)
        self.assertEqual(r_not_arr["status"], "NOT_ARRIVED")
        self.assertFalse(r_not_arr["at_risk"])

        # 2. Safe (1 day since ATA, free_days=5 -> 96h left)
        r_safe = evaluate_free_time_guardian(
            {"name": "ST-2", "ata": (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"), "free_days_dem": 5},
            now_dt=now,
        )
        self.assertEqual(r_safe["status"], "SAFE")
        self.assertFalse(r_safe["at_risk"])
        self.assertAlmostEqual(r_safe["remaining_hours"], 96.0, places=1)

        # 3. Warning 48h (3.5 days since ATA, free_days=5 -> 36h left <= 48h)
        r_warn = evaluate_free_time_guardian(
            {"name": "ST-3", "ata": (now - timedelta(hours=84)).strftime("%Y-%m-%d %H:%M:%S"), "free_days_dem": 5},
            now_dt=now,
        )
        self.assertEqual(r_warn["status"], "WARNING_48H")
        self.assertTrue(r_warn["at_risk"])
        self.assertAlmostEqual(r_warn["remaining_hours"], 36.0, places=1)

        # 4. Expired (6 days since ATA, free_days=5 -> -24h)
        r_exp = evaluate_free_time_guardian(
            {"name": "ST-4", "ata": (now - timedelta(days=6)).strftime("%Y-%m-%d %H:%M:%S"), "free_days_dem": 5},
            now_dt=now,
        )
        self.assertEqual(r_exp["status"], "EXPIRED")
        self.assertTrue(r_exp["at_risk"])
        self.assertLess(r_exp["remaining_hours"], 0)

        # 5. Cleared -> no risk even if ATA was 10 days ago
        r_clr = evaluate_free_time_guardian(
            {"name": "ST-5", "ata": (now - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S"), "free_days_dem": 5},
            now_dt=now,
            clearance_status="CLEARED",
        )
        self.assertEqual(r_clr["status"], "CLEARED")
        self.assertFalse(r_clr["at_risk"])

    def test_predictive_delay_corridor_stagnation_and_congestion(self):
        now = datetime(2026, 12, 3, 12, 0, 0, tzinfo=timezone.utc)
        history = [
            {"carrier": "Maersk", "origin_port": "CNSHA", "destination_port": "VNHCM", "delay_days": 2},
            {"carrier": "Maersk", "origin_port": "CNSHA", "destination_port": "VNHCM", "delay_days": 3},
        ]
        shipment = {
            "name": "ST-M2-1",
            "carrier": "Maersk",
            "origin_port": "CNSHA",
            "destination_port": "VNHCM",
            "status": "In Transit",
            "delay_days": 0,
            "last_synced_at": (now - timedelta(hours=40)).strftime("%Y-%m-%d %H:%M:%S"),
        }

        def port_adapter(pol, pod):
            return {"extra_delay_days": 1.0, "reason": "Tắc nghẽn cảng Cát Lái (+1.0 ngày)."}

        pred = predict_shipment_delay(shipment, historical_records=history, port_congestion_fn=port_adapter, now_dt=now)
        self.assertGreaterEqual(pred["predicted_delay_days"], 3.5)
        self.assertEqual(pred["risk_level"], "High")
        self.assertEqual(pred["carrier_avg_delay_days"], 2.5)

        # Adapter error must not crash prediction
        def broken_adapter(pol, pod):
            raise ConnectionError("Weather API timeout")

        pred_safe = predict_shipment_delay(shipment, historical_records=history, port_congestion_fn=broken_adapter, now_dt=now)
        self.assertEqual(pred_safe["carrier_avg_delay_days"], 2.5)

    def test_rule_06_triggers_48h_early_warning(self):
        today_str = "2026-12-03"
        signals = {
            "current_stage": "Customs",
            "shipment": {
                "shipment_id": "ST-M2-WARN",
                "status": "Customs Clearance",
                "ata": "2026-11-30",  # 3 days at port, free_days=5 -> 48h remaining
                "free_days_dem": 5,
            },
            "documents": {"percentage": 100.0, "missing_urgent": []},
            "customs": {"clearance_status": "NOT CLEARED", "processing_days": 1},
            "cost": {"variance_pct": 0.0, "invoices_total": 1, "cost_finalization_status": "DRAFT"},
            "warehouse": {"receiving_status": "PENDING"},
        }
        rules = evaluate_8_exception_rules("IMP-M2-TEST", signals, as_of_date=today_str)
        rule06 = [r for r in rules if r["rule_code"] == "RULE_06_DEMURRAGE_RISK"]
        self.assertEqual(len(rule06), 1)
        self.assertEqual(rule06[0]["severity"], "High")
        self.assertIn("48h", rule06[0]["title"])


if __name__ == "__main__":
    unittest.main()
