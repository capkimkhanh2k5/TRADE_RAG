"""Tests for M4, M5, M6 dedicated agents and /v1/business/analyze."""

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

from ai_agent.analytics_agent.prompt import ANALYTICS_PLAN_PROMPT, ANALYTICS_SUMMARIZE_PROMPT
from ai_agent.case_agent.digest import DIGEST_SYSTEM_PROMPT
from ai_agent.case_agent.onboarding import ONBOARDING_SYSTEM_PROMPT
from ai_agent.costing_agent.agent import analyze_cost
from ai_agent.costing_agent.invoice_parser import COST_INVOICE_PARSE_PROMPT
from ai_agent.costing_agent.prompt import COST_SYSTEM_PROMPT
from ai_agent.document_agent.checklist_advisor import DOC_CHECKLIST_ADVISE_PROMPT
from ai_agent.document_agent.ocr_extractor import OCR_SYSTEM_PROMPT
from ai_agent.exception_agent.agent import analyze_exception
from ai_agent.exception_agent.prompt import EXCEPTION_SYSTEM_PROMPT
from ai_agent.orchestrator.customs_drafter import CUSTOMS_DRAFTER_PROMPT
from ai_agent.orchestrator.hs_compare import HS_COMPARISON_SYSTEM_PROMPT
from ai_agent.orchestrator.prompts import (
    DIRECT_CHAT_SYSTEM_PROMPT,
    ERP_DATA_SYSTEM_PROMPT,
    HS_RERANK_SYSTEM_PROMPT,
    HYBRID_ERP_RAG_SYSTEM_PROMPT,
    ROUTER_GATE_SYSTEM_PROMPT,
)
from ai_agent.tracking_agent.prompt import TRACKING_SYSTEM_PROMPT
from ai_agent.warehouse_agent.agent import analyze_warehouse
from ai_agent.warehouse_agent.prompt import WAREHOUSE_SYSTEM_PROMPT
from api.main import app
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE


class TestBusinessAgents(unittest.TestCase):
    def test_prompts_are_separated_and_contain_anti_leakage_policy(self):
        # M4 prompt must not be polluted with M5/M6 rules
        self.assertNotIn("handling_draft", COST_SYSTEM_PROMPT)
        self.assertNotIn("Trưởng kho", COST_SYSTEM_PROMPT)
        # M5 prompt must not ask for allocation_options
        self.assertNotIn("allocation_options", WAREHOUSE_SYSTEM_PROMPT)
        # M6 prompt must not ask for handling_draft or allocation_options
        self.assertNotIn("handling_draft", EXCEPTION_SYSTEM_PROMPT)
        self.assertNotIn("allocation_options", EXCEPTION_SYSTEM_PROMPT)

        for prompt in (COST_SYSTEM_PROMPT, WAREHOUSE_SYSTEM_PROMPT, EXCEPTION_SYSTEM_PROMPT):
            self.assertIn("TUYỆT ĐỐI KHÔNG in tên biến", prompt)
            self.assertIn("<erp_facts>", prompt)
        self.assertIn("VAS 02", COST_SYSTEM_PROMPT)
        self.assertIn("1331", COST_SYSTEM_PROMPT)
        self.assertIn("03 ngày", WAREHOUSE_SYSTEM_PROMPT)
        self.assertIn("ROROC", WAREHOUSE_SYSTEM_PROMPT)
        self.assertIn("UCP 600", EXCEPTION_SYSTEM_PROMPT)

    def test_system_prompts_contain_no_internal_module_codes(self):
        self.assertIn("M4", NO_TECHNICAL_LEAKAGE_RULE)
        prompts = {
            "COST_SYSTEM_PROMPT": COST_SYSTEM_PROMPT,
            "WAREHOUSE_SYSTEM_PROMPT": WAREHOUSE_SYSTEM_PROMPT,
            "EXCEPTION_SYSTEM_PROMPT": EXCEPTION_SYSTEM_PROMPT,
            "DIRECT_CHAT_SYSTEM_PROMPT": DIRECT_CHAT_SYSTEM_PROMPT,
            "ERP_DATA_SYSTEM_PROMPT": ERP_DATA_SYSTEM_PROMPT,
            "HYBRID_ERP_RAG_SYSTEM_PROMPT": HYBRID_ERP_RAG_SYSTEM_PROMPT,
            "ROUTER_GATE_SYSTEM_PROMPT": ROUTER_GATE_SYSTEM_PROMPT,
            "HS_RERANK_SYSTEM_PROMPT": HS_RERANK_SYSTEM_PROMPT,
            "HS_COMPARISON_SYSTEM_PROMPT": HS_COMPARISON_SYSTEM_PROMPT,
            "DIGEST_SYSTEM_PROMPT": DIGEST_SYSTEM_PROMPT,
            "ONBOARDING_SYSTEM_PROMPT": ONBOARDING_SYSTEM_PROMPT,
            "OCR_SYSTEM_PROMPT": OCR_SYSTEM_PROMPT,
            "DOC_CHECKLIST_ADVISE_PROMPT": DOC_CHECKLIST_ADVISE_PROMPT,
            "TRACKING_SYSTEM_PROMPT": TRACKING_SYSTEM_PROMPT,
            "COST_INVOICE_PARSE_PROMPT": COST_INVOICE_PARSE_PROMPT,
            "CUSTOMS_DRAFTER_PROMPT": CUSTOMS_DRAFTER_PROMPT,
            "ANALYTICS_PLAN_PROMPT": ANALYTICS_PLAN_PROMPT,
            "ANALYTICS_SUMMARIZE_PROMPT": ANALYTICS_SUMMARIZE_PROMPT,
        }
        self.assertGreaterEqual(len(prompts), 15)
        for name, prompt_text in prompts.items():
            stripped = prompt_text.replace(NO_TECHNICAL_LEAKAGE_RULE, "")
            self.assertIsNone(
                re.search(r"\bM[1-7]\b", stripped),
                f"{name} leaked internal module label M1-M7 outside NO_TECHNICAL_LEAKAGE_RULE",
            )

    def test_cost_agent_filters_rules_and_renders_sections_and_tables(self):
        captured = {}

        def fake_llm(messages, json_schema=None):
            captured["messages"] = messages
            captured["schema"] = json_schema
            payload = {
                "analysis": "## Biến động chi phí\n| Hạng mục | Chênh lệch |\n| --- | --- |\n| Cước biển | +120 USD |\n### Đề xuất\n- Chọn theo giá trị.",
                "allocation_options": [
                    {"rule": "By Value", "reason": "Giá trị hàng đồng nhất"},
                    {"rule": "By Weight", "reason": "Không đủ trọng lượng"},
                ],
            }
            return {"success": True, "content": json.dumps(payload), "model": "gemini-3.8-flash-tiered", "provider": "cliproxyapi"}

        res = analyze_cost(
            {"case_id": "IMP-2026-0001", "available_allocation_rules": ["By Value"]},
            available_allocation_rules=["By Value"],
            llm_fn=fake_llm,
        )
        self.assertTrue(res["ok"])
        self.assertIn("<erp_facts>", captured["messages"][1]["content"])
        self.assertIn("<h3>Biến động chi phí</h3>", res["analysis_html"])
        self.assertIn("<h4>Đề xuất</h4>", res["analysis_html"])
        self.assertIn("<table class=\"table table-bordered table-sm\">", res["analysis_html"])
        self.assertEqual([o["rule"] for o in res["allocation_options"]], ["By Value"])

    def test_warehouse_and_exception_agents_enforce_constraints_and_closed_case(self):
        def fake_wh_llm(messages, json_schema=None):
            payload = {
                "analysis": "## Kiểm đếm kho\n- Đạt 975, hỏng 10, thiếu 15.",
                "handling_draft": "Xác nhận nhập 975 đạt, cách ly 10 hỏng.",
                "work_items": [
                    {
                        "exception_id": "EXC-1",
                        "department": "Warehouse",
                        "action_title": "Trưởng kho: Xử lý chênh lệch nhập kho",
                        "notes": "Kiểm tra biên bản kho",
                        "priority": "High",
                    },
                    {
                        "exception_id": "EXC-FAKE",
                        "department": "Warehouse",
                        "action_title": "Trưởng kho: Xử lý chênh lệch nhập kho",
                        "notes": "Fake",
                        "priority": "High",
                    },
                ],
            }
            return {"success": True, "content": json.dumps(payload), "model": "gemini-3.8-flash-tiered"}

        res = analyze_warehouse(
            {"case_id": "IMP-2026-0001"},
            allowed_departments=["Warehouse", "Logistics"],
            exception_ids=["EXC-1"],
            responsibilities={"EXC-1": ["Trưởng kho: Xử lý chênh lệch nhập kho"]},
            case_status="Active",
            llm_fn=fake_wh_llm,
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["handling_draft"], "Xác nhận nhập 975 đạt, cách ly 10 hỏng.")
        self.assertEqual(len(res["work_items"]), 1)

        closed_res = analyze_exception(
            {"case_id": "IMP-2026-0001"},
            allowed_departments=["Warehouse"],
            exception_ids=["EXC-1"],
            case_status="Closed",
            llm_fn=lambda m, json_schema=None: {
                "success": True,
                "content": json.dumps(
                    {
                        "analysis": "## Hồ sơ đã đóng\nChỉ tra cứu kết quả.",
                        "work_items": [
                            {
                                "exception_id": "EXC-1",
                                "department": "Warehouse",
                                "action_title": "Should be stripped",
                                "notes": "No-op",
                                "priority": "Low",
                            }
                        ],
                    }
                ),
            },
        )
        self.assertTrue(closed_res["ok"])
        self.assertEqual(closed_res["work_items"], [])

    def test_v1_business_analyze_route(self):
        client = TestClient(app)
        with patch.dict(os.environ, {"AI_AGENT_SERVICE_TOKEN": "tok-1"}, clear=False):
            with patch(
                "api.main.analyze_cost",
                return_value={
                    "ok": True,
                    "analysis_markdown": "## OK",
                    "analysis_html": "<h3>OK</h3>",
                    "allocation_options": [],
                    "handling_draft": "",
                    "work_items": [],
                    "meta": {"model": "gemini-3.8-flash-tiered", "provider": "cliproxyapi"},
                    "error": "",
                },
            ):
                resp = client.post(
                    "/v1/business/analyze",
                    headers={"X-AI-Agent-Token": "tok-1"},
                    json={
                        "contract_version": "v1",
                        "task": "cost",
                        "case_status": "Active",
                        "erp_facts": {"case_id": "IMP-2026-0001"},
                    },
                )
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(resp.json()["ok"])

                bad_ver = client.post(
                    "/v1/business/analyze",
                    headers={"X-AI-Agent-Token": "tok-1"},
                    json={"contract_version": "v2", "task": "cost"},
                )
                self.assertEqual(bad_ver.status_code, 422)


if __name__ == "__main__":
    unittest.main()
