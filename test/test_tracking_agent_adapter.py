"""Tests for hybrid predictive_guardian.analyze_shipment_risk_ai adapter."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from logistics_wizard.predictive_guardian import analyze_shipment_risk_ai


class TestTrackingAgentAdapter(unittest.TestCase):
    def test_hybrid_tracking_advisor_combines_deterministic_math_and_llm_client(self):
        ata = (datetime.now(timezone.utc) - timedelta(days=4)).strftime("%Y-%m-%d %H:%M:%S")
        shipment_doc = {
            "name": "SHP-TEST-01",
            "trade_case": "IMP-2026-0001",
            "carrier": "ONE",
            "status": "In Transit",
            "ata": ata,
            "free_days_dem": 5,
            "delay_days": 2.0,
        }
        captured = {}

        def fake_client(facts):
            captured["facts"] = facts
            return {
                "ok": True,
                "risk_summary": "Còn ~24h free-time.",
                "analysis_html": "<h3>Đánh giá</h3><p>Cần thông quan gấp</p>",
                "recommended_actions": [
                    {"title": "Đẩy thông quan", "owner_role": "Hải quan", "urgency": "Urgent", "rationale": "Sắp hết hạn DEM"}
                ],
                "partner_message_draft": "Nhờ kiểm tra lệnh giao hàng gấp.",
                "meta": {"model": "gemini-3.8-flash-tiered"},
            }

        res = analyze_shipment_risk_ai(
            "SHP-TEST-01",
            shipment_doc=shipment_doc,
            case_context={"trade_type": "Import", "customs_cleared": 0, "document_readiness_pct": 85},
            client_fn=fake_client,
        )
        self.assertTrue(res["ok"])
        self.assertFalse(res["fallback_used"])
        self.assertEqual(res["trade_case"], "IMP-2026-0001")
        self.assertEqual(res["free_time_guardian"]["status"], "WARNING_48H")
        self.assertTrue(res["free_time_guardian"]["at_risk"])
        self.assertEqual(captured["facts"]["predictive_delay"]["risk_level"], "Medium")
        self.assertEqual(res["recommended_actions"][0]["owner_role"], "Hải quan")

    def test_hybrid_tracking_advisor_graceful_fallback_when_service_down(self):
        shipment_doc = {
            "name": "SHP-TEST-02",
            "carrier": "MAERSK",
            "status": "Delayed",
            "delay_days": 4.0,
        }
        res = analyze_shipment_risk_ai(
            "SHP-TEST-02",
            shipment_doc=shipment_doc,
            case_context={},
            client_fn=lambda facts: {"ok": False, "error": "connection refused"},
        )
        self.assertTrue(res["ok"])
        self.assertTrue(res["fallback_used"])
        self.assertEqual(res["predictive_delay"]["risk_level"], "High")
        self.assertIn("4.0 ngày", res["analysis_html"])


if __name__ == "__main__":
    unittest.main()
