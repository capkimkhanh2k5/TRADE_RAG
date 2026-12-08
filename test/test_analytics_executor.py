"""Tests for zero-trust Frappe ORM multi-case NLQ executor & orchestrator detection."""

from __future__ import annotations

import unittest

from logistics_wizard.copilot_engine.analytics_executor import (
    execute_safe_orm_plan,
    is_multi_case_analytics_query,
    run_nlq_query,
    validate_query_plan,
)


class TestAnalyticsExecutor(unittest.TestCase):
    def test_multi_case_detection_respects_explicit_case_id(self):
        self.assertTrue(is_multi_case_analytics_query("Tổng giá trị các lô nhập từ Nhật tháng này?", None))
        self.assertTrue(is_multi_case_analytics_query("Liệt kê các lô đang trễ > 3 ngày", None))
        self.assertFalse(is_multi_case_analytics_query("Tổng chi phí lô IMP-2026-0001", "IMP-2026-0001"))
        self.assertFalse(is_multi_case_analytics_query("Trạng thái tờ khai này thế nào", None))

    def test_validate_query_plan_rejects_unauthorized_doctype_field_and_sqli(self):
        with self.assertRaises(ValueError):
            validate_query_plan({"supported": True, "doctype": "User", "fields": ["name"]})

        with self.assertRaises(ValueError):
            validate_query_plan({"supported": True, "doctype": "Trade Case", "fields": ["name", "docstatus; DROP TABLE"]})

        with self.assertRaises(ValueError):
            validate_query_plan(
                {
                    "supported": True,
                    "doctype": "Trade Case",
                    "fields": ["name"],
                    "filters": [{"field": "status", "op": "REGEXP", "value": ".*"}],
                }
            )

    def test_execute_safe_orm_plan_enforces_rbac_and_computes_groups(self):
        plan = {
            "supported": True,
            "doctype": "Shipment Tracking",
            "fields": ["name", "trade_case", "carrier", "delay_days"],
            "filters": [{"field": "delay_days", "op": ">", "value": 3}],
            "group_by": "carrier",
            "aggregates": [
                {"op": "count", "field": "name", "alias": "shipment_count"},
                {"op": "avg", "field": "delay_days", "alias": "avg_delay"},
            ],
            "order_by": "delay_days",
            "order_dir": "desc",
            "limit": 20,
        }

        with self.assertRaises(PermissionError):
            execute_safe_orm_plan(
                plan,
                list_fn=lambda *a, **kw: [],
                permission_fn=lambda dt, ptype: False,
            )

        sample_rows = [
            {"name": "SHP-1", "trade_case": "IMP-1", "carrier": "ONE", "delay_days": 6},
            {"name": "SHP-2", "trade_case": "IMP-2", "carrier": "ONE", "delay_days": 4},
            {"name": "SHP-3", "trade_case": "IMP-3", "carrier": "MAERSK", "delay_days": 5},
        ]
        res = execute_safe_orm_plan(
            plan,
            list_fn=lambda dt, **kw: sample_rows,
            permission_fn=lambda dt, ptype: True,
        )
        self.assertEqual(res["summary_stats"]["total_matched"], 3)
        self.assertEqual(res["summary_stats"]["aggregates"]["shipment_count"], 3)
        self.assertEqual(res["summary_stats"]["aggregates"]["avg_delay"], 5.0)
        by_carrier = {g["carrier"]: g for g in res["summary_stats"]["groups"]}
        self.assertEqual(by_carrier["ONE"]["shipment_count"], 2)
        self.assertEqual(by_carrier["ONE"]["avg_delay"], 5.0)

    def test_run_nlq_query_sanitizes_summary_html(self):
        res = run_nlq_query(
            "Liệt kê các lô đang trễ",
            plan_fn=lambda q, today: {
                "ok": True,
                "query_plan": {
                    "supported": True,
                    "doctype": "Shipment Tracking",
                    "fields": ["name", "carrier", "delay_days"],
                    "filters": [{"field": "delay_days", "op": ">", "value": 0}],
                    "limit": 10,
                },
            },
            list_fn=lambda dt, **kw: [{"name": "SHP-1", "carrier": "ONE", "delay_days": 4}],
            permission_fn=lambda dt, ptype: True,
            summarize_fn=lambda **kw: {
                "ok": True,
                "summary_markdown": "OK",
                "summary_html": "<p>Có 1 lô trễ</p><script>alert(1)</script>",
                "meta": {"model": "gemini-3.5-flash-lite"},
            },
        )
        self.assertTrue(res["ok"])
        self.assertIn("<p>Có 1 lô trễ</p>", res["answer_html"])
        self.assertNotIn("<script>", res["answer_html"])


if __name__ == "__main__":
    unittest.main()
