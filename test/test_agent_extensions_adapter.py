"""Tests for thin Frappe adapters of the 3 agent extensions (costing, document, customs)."""

from __future__ import annotations

import unittest

from logistics_wizard.costing_engine.api import (
    add_cost_items_draft_from_ai,
    clear_mock_cost_sheet_registry,
    parse_cost_invoice_ai,
    register_mock_cost_sheet,
)
from logistics_wizard.customs_engine.api import (
    apply_customs_descriptions_draft,
    draft_customs_item_description_ai,
    in_memory_customs_store,
)
from logistics_wizard.document_engine.api import (
    add_case_documents_from_ai,
    advise_case_document_checklist_ai,
)
from logistics_wizard.document_engine.checklist_manager import in_memory_document_store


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

    def test_add_cost_items_draft_from_ai_appends_draft_and_blocks_submitted_or_closed(self):
        clear_mock_cost_sheet_registry()
        register_mock_cost_sheet(
            "IMP-TEST-01",
            {
                "name": "TCS-TEST-01",
                "trade_case": "IMP-TEST-01",
                "docstatus": 0,
                "case_status": "Customs Clearance",
                "cost_items": [],
            },
        )
        ok_res = add_cost_items_draft_from_ai(
            case_id="IMP-TEST-01",
            cost_sheet_name="TCS-TEST-01",
            items=[{"cost_type": "Freight", "cost_description": "Ocean Freight", "actual_cost": 1250, "currency": "USD"}],
        )
        self.assertTrue(ok_res["ok"])
        self.assertEqual(ok_res["added_count"], 1)
        self.assertEqual(ok_res["status"], "Draft")

        register_mock_cost_sheet(
            "IMP-TEST-SUB",
            {"name": "TCS-TEST-SUB", "trade_case": "IMP-TEST-SUB", "docstatus": 1, "cost_items": []},
        )
        blocked_sub = add_cost_items_draft_from_ai(
            cost_sheet_name="TCS-TEST-SUB",
            items=[{"cost_type": "Port", "actual_cost": 100}],
        )
        self.assertFalse(blocked_sub["ok"])
        clear_mock_cost_sheet_registry()

    def test_apply_customs_descriptions_draft_and_add_case_documents_guards(self):
        in_memory_customs_store.reset()
        in_memory_customs_store.save(
            {
                "name": "CDEC-PREP",
                "trade_case": "IMP-B1",
                "workflow_status": "Preparing",
                "docstatus": 0,
                "items": [{"item_code": "A1", "description": "Old text"}],
            }
        )
        ok_cus = apply_customs_descriptions_draft(
            "CDEC-PREP",
            [{"item_code": "A1", "description": "Xe ô tô điện mới 100% " + ("x" * 220)}],
        )
        self.assertTrue(ok_cus["ok"])
        self.assertLessEqual(len(in_memory_customs_store.get("CDEC-PREP")["items"][0]["description"]), 200)

        in_memory_customs_store.save(
            {
                "name": "CDEC-LOCKED",
                "trade_case": "IMP-B1",
                "workflow_status": "Cleared",
                "docstatus": 0,
                "items": [{"item_code": "A1", "description": "Final"}],
            }
        )
        blocked_cus = apply_customs_descriptions_draft("CDEC-LOCKED", [{"item_code": "A1", "description": "New"}])
        self.assertFalse(blocked_cus["ok"])
        in_memory_customs_store.reset()

        in_memory_document_store.reset()
        in_memory_document_store.save({"trade_case": "IMP-B2", "document_code": "DOC-INV", "document_name": "Invoice"})
        doc_res = add_case_documents_from_ai(
            "IMP-B2",
            [
                {"document_code": "DOC-INV", "document_name": "Invoice", "priority": "Mandatory"},
                {"document_code": "DOC-CO", "document_name": "Certificate of Origin", "priority": "Mandatory"},
            ],
        )
        self.assertTrue(doc_res["ok"])
        self.assertEqual(doc_res["created_count"], 1)
        self.assertEqual(doc_res["skipped_codes"], ["DOC-INV"])

        closed_res = add_case_documents_from_ai(
            "IMP-B2",
            [{"document_code": "DOC-PL", "document_name": "Packing List", "priority": "Mandatory"}],
            case_status="Closed",
        )
        self.assertFalse(closed_res["ok"])
        in_memory_document_store.reset()


if __name__ == "__main__":
    unittest.main()
