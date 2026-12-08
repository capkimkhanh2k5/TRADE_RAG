"""Unit & API tests for analytics_agent (safe multi-case NLQ without raw SQL)."""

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

from ai_agent.analytics_agent import (
    ANALYTICS_PLAN_PROMPT,
    ANALYTICS_SUMMARIZE_PROMPT,
    plan_nlq_query,
    summarize_nlq_results,
    validate_and_sanitize_plan,
)
from api.main import app
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE


class TestAnalyticsAgent(unittest.TestCase):
    def test_analytics_prompts_have_no_internal_module_codes(self):
        for prompt in (ANALYTICS_PLAN_PROMPT, ANALYTICS_SUMMARIZE_PROMPT):
            stripped = prompt.replace(NO_TECHNICAL_LEAKAGE_RULE, "")
            self.assertIsNone(re.search(r"\bM[1-7]\b", stripped))
            self.assertIn("KHÔNG", prompt)
        self.assertIn("Trade Cost Sheet", ANALYTICS_PLAN_PROMPT)
        self.assertIn('group_by: "currency"', ANALYTICS_PLAN_PROMPT)

    def test_validate_and_sanitize_plan_enforces_whitelist_and_rejects_injection(self):
        valid_cost = validate_and_sanitize_plan(
            {
                "supported": True,
                "doctype": "Trade Cost Sheet",
                "fields": ["name", "currency", "total_actual_cost"],
                "group_by": "currency",
                "aggregates": [{"op": "sum", "field": "total_actual_cost", "alias": "sum_actual"}],
            }
        )
        self.assertTrue(valid_cost["supported"])
        self.assertEqual(valid_cost["doctype"], "Trade Cost Sheet")
        valid = validate_and_sanitize_plan(
            {
                "supported": True,
                "doctype": "Trade Case",
                "fields": ["name", "case_title", "order_amount"],
                "filters": [{"field": "origin_country", "op": "like", "value": "Japan"}],
                "group_by": "status",
                "aggregates": [{"op": "sum", "field": "order_amount", "alias": "total_amount"}],
                "order_by": "order_amount",
                "order_dir": "desc",
                "limit": 999,
            }
        )
        self.assertTrue(valid["supported"])
        self.assertEqual(valid["limit"], 50)
        self.assertIn("status", valid["fields"])

        bad_dt = validate_and_sanitize_plan({"supported": True, "doctype": "User", "fields": ["email"]})
        self.assertFalse(bad_dt["supported"])

        bad_field = validate_and_sanitize_plan(
            {"supported": True, "doctype": "Trade Case", "fields": ["name", "password"]}
        )
        self.assertFalse(bad_field["supported"])

        sqli = validate_and_sanitize_plan(
            {
                "supported": True,
                "doctype": "Trade Case",
                "fields": ["name"],
                "order_by": "name; DROP TABLE tabUser",
            }
        )
        self.assertFalse(sqli["supported"])

        alias_sort_and_multi_group = validate_and_sanitize_plan(
            {
                "supported": True,
                "doctype": "Trade Case",
                "fields": ["name", "currency", "status", "order_amount"],
                "group_by": ["status", "currency"],
                "aggregates": [{"op": "sum", "field": "order_amount", "alias": "total_order_amount"}],
                "order_by": "total_order_amount",
                "order_dir": "desc",
            }
        )
        self.assertTrue(alias_sort_and_multi_group["supported"])
        self.assertIsNone(alias_sort_and_multi_group["order_by"])
        self.assertEqual(alias_sort_and_multi_group["group_by"], "currency")
        self.assertIn("status", alias_sort_and_multi_group["fields"])

    def test_plan_and_summarize_nlq_and_v1_routes(self):
        plan_res = plan_nlq_query(
            "Liệt kê các lô đang trễ hơn 3 ngày",
            today_iso="2026-12-06",
            llm_fn=lambda msgs, json_schema=None: {
                "success": True,
                "content": json.dumps(
                    {
                        "supported": True,
                        "doctype": "Shipment Tracking",
                        "fields": ["name", "trade_case", "carrier", "delay_days"],
                        "filters": [{"field": "delay_days", "op": ">", "value": 3}],
                        "order_by": "delay_days",
                        "order_dir": "desc",
                        "limit": 10,
                        "intent_summary": "Tìm các vận đơn đang trễ hơn 3 ngày",
                    }
                ),
                "model": "gemini-3.8-flash-tiered",
            },
        )
        self.assertTrue(plan_res["ok"])
        self.assertEqual(plan_res["query_plan"]["doctype"], "Shipment Tracking")

        sum_fb = summarize_nlq_results(
            question="Liệt kê các lô trễ",
            query_plan=plan_res["query_plan"],
            rows=[{"name": "SHIP-01", "trade_case": "IMP-2026-0001", "carrier": "ONE", "delay_days": 5}],
            summary_stats={"total_matched": 1, "aggregates": {}, "groups": []},
            llm_fn=lambda msgs: {"success": False, "error": "timeout"},
        )
        self.assertTrue(sum_fb["ok"])
        self.assertTrue(sum_fb["fallback_used"])
        self.assertIn("SHIP-01", sum_fb["summary_html"])
        self.assertIn("<table", sum_fb["summary_html"])

        client = TestClient(app)
        with patch.dict(os.environ, {"AI_AGENT_SERVICE_TOKEN": "tok-analytics"}, clear=False):
            with patch("api.main.plan_nlq_query", return_value=plan_res), patch(
                "api.main.summarize_nlq_results", return_value=sum_fb
            ):
                r1 = client.post(
                    "/v1/analytics/plan",
                    headers={"X-AI-Agent-Token": "tok-analytics"},
                    json={"contract_version": "v1", "question": "Liệt kê các lô trễ"},
                )
                self.assertEqual(r1.status_code, 200)
                self.assertTrue(r1.json()["ok"])

                r2 = client.post(
                    "/v1/analytics/summarize",
                    headers={"X-AI-Agent-Token": "tok-analytics"},
                    json={
                        "contract_version": "v1",
                        "question": "Liệt kê các lô trễ",
                        "query_plan": plan_res["query_plan"],
                        "rows": [],
                        "summary_stats": {"total_matched": 0},
                    },
                )
                self.assertEqual(r2.status_code, 200)
                self.assertIn("<table", r2.json()["summary_html"])


if __name__ == "__main__":
    unittest.main()
