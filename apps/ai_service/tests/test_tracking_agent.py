"""Unit & API tests for Control Tower tracking_agent."""

from __future__ import annotations

import json
import os
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

AI_ROOT = Path(__file__).resolve().parents[1]
if str(AI_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ROOT))

from fastapi.testclient import TestClient

from ai_agent.tracking_agent import TRACKING_SYSTEM_PROMPT, analyze_tracking_risk
from api.main import app
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE


class TestTrackingAgent(unittest.TestCase):
    def test_tracking_prompt_contains_no_internal_module_codes(self):
        stripped = TRACKING_SYSTEM_PROMPT.replace(NO_TECHNICAL_LEAKAGE_RULE, "")
        self.assertIsNone(re.search(r"\bM[1-7]\b", stripped))
        self.assertIn("<erp_facts>", TRACKING_SYSTEM_PROMPT)
        self.assertIn("Storage", TRACKING_SYSTEM_PROMPT)
        self.assertIn("VGM Cut-off", TRACKING_SYSTEM_PROMPT)

    def test_analyze_tracking_risk_and_fallback_and_route(self):
        facts = {
            "shipment": {"name": "SHP-2026-0009", "carrier": "ONE", "delay_days": 2, "free_days_dem": 5},
            "predictive_delay": {"predicted_delay_days": 3.5, "risk_level": "High", "reasons": ["Tắc nghẽn cảng +1.5 ngày"]},
            "free_time_guardian": {"status": "WARNING_48H", "at_risk": True, "remaining_hours": 30.0, "message": "Cảnh báo Free-time 48h"},
        }
        res = analyze_tracking_risk(
            facts,
            llm_fn=lambda msgs, json_schema=None: {
                "success": True,
                "content": json.dumps(
                    {
                        "analysis": "## Đánh giá rủi ro hành trình & DEM/DET\n- Nguy cơ phát sinh phí lưu bãi sau 30 giờ.",
                        "risk_summary": "Trễ 3.5 ngày và chỉ còn 30 giờ miễn lưu DEM/DET.",
                        "recommended_actions": [
                            {
                                "title": "Xin gia hạn thêm 3 ngày DEM/DET",
                                "owner_role": "Vận tải",
                                "urgency": "Urgent",
                                "rationale": "Chỉ còn 30 giờ free-time.",
                            },
                            {
                                "title": "Invalid action without title",
                                "owner_role": "Kho",
                                "urgency": "InvalidLevel",
                                "rationale": "x",
                            },
                        ],
                        "partner_message_draft": "Kính gửi đội chứng từ ONE, đề nghị hỗ trợ gia hạn thêm 3 ngày DEM cho vận đơn SHP-2026-0009.",
                    }
                ),
                "model": "gemini-3.8-flash-tiered",
            },
        )
        self.assertTrue(res["ok"])
        self.assertIn("<h3>Đánh giá rủi ro hành trình &amp; DEM/DET</h3>", res["analysis_html"])
        self.assertEqual(res["recommended_actions"][0]["urgency"], "Urgent")
        self.assertEqual(res["recommended_actions"][1]["urgency"], "Medium")
        self.assertIn("ONE", res["partner_message_draft"])

        fb = analyze_tracking_risk(facts, llm_fn=lambda m, json_schema=None: {"success": False, "error": "down"})
        self.assertFalse(fb["ok"])
        self.assertIn("SHP-2026-0009", fb["analysis_html"])

        client = TestClient(app)
        with patch.dict(os.environ, {"AI_AGENT_SERVICE_TOKEN": "tok-trk"}, clear=False):
            with patch("api.main.analyze_tracking_risk", return_value=res):
                resp = client.post(
                    "/v1/tracking/analyze",
                    headers={"X-AI-Agent-Token": "tok-trk"},
                    json={"contract_version": "v1", "shipment_facts": facts},
                )
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(resp.json()["ok"])


if __name__ == "__main__":
    unittest.main()
