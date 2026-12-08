"""Unit & API tests for Cost Invoice Parser, Document Checklist Advisor, and Customs Description Drafter."""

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

from ai_agent.costing_agent.invoice_parser import COST_INVOICE_PARSE_PROMPT, parse_cost_invoice
from ai_agent.document_agent.checklist_advisor import DOC_CHECKLIST_ADVISE_PROMPT, advise_document_checklist
from ai_agent.orchestrator.customs_drafter import CUSTOMS_DRAFTER_PROMPT, draft_customs_descriptions
from api.main import app
from core.prompt_policy import NO_TECHNICAL_LEAKAGE_RULE


class TestAgentExtensions(unittest.TestCase):
    def test_extension_prompts_contain_no_internal_module_codes(self):
        for prompt in (COST_INVOICE_PARSE_PROMPT, DOC_CHECKLIST_ADVISE_PROMPT, CUSTOMS_DRAFTER_PROMPT):
            stripped = prompt.replace(NO_TECHNICAL_LEAKAGE_RULE, "")
            self.assertIsNone(re.search(r"\bM[1-7]\b", stripped))
        self.assertIn("Subtotal", COST_INVOICE_PARSE_PROMPT)
        self.assertIn("Institute Cargo Clauses (A)", DOC_CHECKLIST_ADVISE_PROMPT)
        self.assertIn("UCP 600", DOC_CHECKLIST_ADVISE_PROMPT)
        self.assertIn("200 ký tự", CUSTOMS_DRAFTER_PROMPT)
        self.assertIn("18/2019/QĐ-TTg", CUSTOMS_DRAFTER_PROMPT)

    def test_cost_invoice_parser_and_route(self):
        res = parse_cost_invoice(
            "DEBIT NOTE DN-2026-88 - Maersk Vietnam\n1. Ocean Freight: 1200 USD\n2. Unknown surcharge: 50 USD",
            default_currency="USD",
            llm_fn=lambda msgs, json_schema=None: {
                "success": True,
                "content": json.dumps(
                    {
                        "invoice_number": "DN-2026-88",
                        "invoice_date": "2026-12-01",
                        "service_provider": "Maersk Vietnam",
                        "currency": "USD",
                        "items": [
                            {"cost_type": "Freight", "cost_description": "Ocean Freight", "actual_cost": 1200},
                            {"cost_type": "InvalidType", "cost_description": "Misc surcharge", "actual_cost": 50},
                        ],
                        "warnings": [],
                    }
                ),
            },
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["invoice_number"], "DN-2026-88")
        self.assertEqual(res["items"][0]["cost_type"], "Freight")
        self.assertEqual(res["items"][1]["cost_type"], "Other")

        client = TestClient(app)
        with patch.dict(os.environ, {"AI_AGENT_SERVICE_TOKEN": "tok-ext"}, clear=False):
            with patch("api.main.parse_cost_invoice", return_value=res):
                resp = client.post(
                    "/v1/cost/parse-invoice",
                    headers={"X-AI-Agent-Token": "tok-ext"},
                    json={"contract_version": "v1", "invoice_text": "Ocean Freight 1200 USD"},
                )
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.json()["items"][0]["actual_cost"], 1200.0)

    def test_document_checklist_advisor_and_route(self):
        res = advise_document_checklist(
            {"trade_type": "Import", "incoterm": "CIF", "existing_documents": [{"document_code": "CI", "status": "Verified"}]},
            llm_fn=lambda msgs, json_schema=None: {
                "success": True,
                "content": json.dumps(
                    {
                        "summary_markdown": "## Rà soát chứng từ CIF\n- Cần bổ sung đơn bảo hiểm hàng hóa.",
                        "missing_or_recommended": [
                            {
                                "document_code": "INS",
                                "document_name": "Đơn bảo hiểm hàng hóa (Insurance Policy)",
                                "priority": "Mandatory",
                                "reason": "Điều kiện CIF yêu cầu người bán mua bảo hiểm tối thiểu.",
                                "stage_needed": "Customs Clearance",
                            }
                        ],
                        "compliance_notes": ["Kiểm tra điều khoản A/C trên đơn bảo hiểm."],
                    }
                ),
            },
        )
        self.assertTrue(res["ok"])
        self.assertIn("<h3>Rà soát chứng từ CIF</h3>", res["summary_html"])
        self.assertEqual(res["missing_or_recommended"][0]["document_code"], "INS")

        client = TestClient(app)
        with patch.dict(os.environ, {"AI_AGENT_SERVICE_TOKEN": "tok-ext"}, clear=False):
            with patch("api.main.advise_document_checklist", return_value=res):
                resp = client.post(
                    "/v1/document/checklist-advise",
                    headers={"X-AI-Agent-Token": "tok-ext"},
                    json={"contract_version": "v1", "case_facts": {"trade_type": "Import"}},
                )
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(resp.json()["ok"])

    def test_customs_description_drafter_and_route(self):
        res = draft_customs_descriptions(
            [{"item_code": "ITM-01", "item_name": "Industrial Air Conditioner 24000BTU", "description": "Wall split AC"}],
            trade_type="Import",
            llm_fn=lambda msgs, json_schema=None: {
                "success": True,
                "content": json.dumps(
                    {
                        "items": [
                            {
                                "item_code": "ITM-01",
                                "commercial_name": "Industrial Air Conditioner 24000BTU",
                                "standardized_description_vi": "Máy điều hòa không khí công nghiệp 24000 BTU, mới 100%",
                                "standardized_description_en": "Industrial air conditioner 24000 BTU, brand new",
                                "missing_attributes": ["Model", "Hãng sản xuất"],
                                "specialized_inspection_flags": ["Kiểm tra hiệu suất năng lượng tối thiểu"],
                            }
                        ],
                        "compliance_reminder": "Chuyên viên tự rà soát trước khi khai VNACCS.",
                    }
                ),
            },
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["items"][0]["missing_attributes"], ["Model", "Hãng sản xuất"])

        client = TestClient(app)
        with patch.dict(os.environ, {"AI_AGENT_SERVICE_TOKEN": "tok-ext"}, clear=False):
            with patch("api.main.draft_customs_descriptions", return_value=res):
                resp = client.post(
                    "/v1/customs/draft-description",
                    headers={"X-AI-Agent-Token": "tok-ext"},
                    json={"contract_version": "v1", "items": [{"item_name": "AC"}]},
                )
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(resp.json()["ok"])


if __name__ == "__main__":
    unittest.main()
