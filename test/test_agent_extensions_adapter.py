"""Tests for thin Frappe adapters of the 3 agent extensions (costing, document, customs)."""

from __future__ import annotations

import unittest

from logistics_wizard.costing_engine.api import parse_cost_invoice_ai
from logistics_wizard.customs_engine.api import draft_customs_item_description_ai
from logistics_wizard.document_engine.api import advise_case_document_checklist_ai


class TestAgentExtensionsAdapter(unittest.TestCase):
    def test_parse_cost_invoice_ai_returns_draft_without_mutation(self):
        captured = {}

        def fake_client(text, currency):
            captured["text"] = text
            captured["currency"] = currency
            return {
                "ok": True,
                "items": [{"cost_type": "Freight", "cost_description": "Ocean Freight", "actual_cost": 950.0}],
            }

        res = parse_cost_invoice_ai("Ocean Freight 950 USD", default_currency="USD", client_fn=fake_client)
        self.assertTrue(res["ok"])
        self.assertEqual(captured["currency"], "USD")
        self.assertEqual(res["items"][0]["cost_type"], "Freight")

    def test_advise_case_document_checklist_ai_delegates_cleanly(self):
        captured = {}

        def fake_client(facts):
            captured["facts"] = facts
            return {
                "ok": True,
                "summary_html": "<p>Thiếu đơn bảo hiểm CIF</p>",
                "missing_or_recommended": [{"document_name": "Insurance Policy", "priority": "Mandatory"}],
            }

        res = advise_case_document_checklist_ai(
            "IMP-2026-0001",
            case_facts={"trade_type": "Import", "incoterm": "CIF"},
            client_fn=fake_client,
        )
        self.assertTrue(res["ok"])
        self.assertEqual(captured["facts"]["incoterm"], "CIF")

    def test_draft_customs_item_description_ai_delegates_cleanly(self):
        res = draft_customs_item_description_ai(
            items=[{"item_code": "A1", "item_name": "Router Wi-Fi 6"}],
            trade_type="Import",
            client_fn=lambda items, tt: {
                "ok": True,
                "items": [{"item_code": "A1", "standardized_description_vi": "Bộ định tuyến không dây Wi-Fi 6"}],
            },
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["items"][0]["item_code"], "A1")


if __name__ == "__main__":
    unittest.main()
