"""Tests for M1 Case Agent (Digest v5 cache stability, Onboarding) and M3 Document OCR Agent."""

from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

AI_ROOT = Path(__file__).resolve().parents[1]
if str(AI_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ROOT))

from fastapi.testclient import TestClient

from ai_agent.case_agent.digest import build_digest_signature, generate_digest
from ai_agent.document_agent.ocr_extractor import extract_entities
from api.main import app


class TestCaseAndDocumentAgents(unittest.TestCase):
    def test_digest_v5_ignores_volatile_action_notes_and_short_circuits_closed(self):
        base_overview = {
            "case_id": "IMP-2026-0009",
            "header": {"case_id": "IMP-2026-0009", "trade_type": "Import", "health": "Attention", "status": "Active"},
            "lifecycle": {"current_stage": "Warehouse"},
            "shipment_summary": {"delay_days": 0, "status": "Completed"},
            "document_readiness": {"percentage": 100.0, "missing_urgent": []},
            "customs_readiness": {"status": "CLEARED", "clearance_status": "CLEARED"},
            "cost_summary": {"variance_pct": 4.0, "currency": "USD"},
            "open_exceptions": {"total_open": 1},
            "action_items": [
                {"action_title": "Kiểm đếm kho", "status": "Open", "notes": "Ghi chú dài ban đầu " * 20}
            ],
            "next_steps": [{"label": "Xử lý chênh lệch", "blocked": False, "reason": "Cần kiểm tra"}],
        }
        edited_overview = json.loads(json.dumps(base_overview))
        edited_overview["action_items"][0]["notes"] = "Đã cập nhật ghi chú rất dài khác hẳn"

        sig1 = build_digest_signature(base_overview)
        sig2 = build_digest_signature(edited_overview)
        self.assertEqual(sig1["digest_version"], "m46-accept-v5")
        self.assertEqual(sig1, sig2)

        closed_overview = json.loads(json.dumps(base_overview))
        closed_overview["header"]["status"] = "Closed"
        called = {"n": 0}
        res_closed = generate_digest(closed_overview, llm_fn=lambda *a, **kw: called.update(n=called["n"] + 1) or {})
        self.assertEqual(res_closed["source"], "completed_case")
        self.assertEqual(called["n"], 0)

    def test_v1_case_and_document_routes(self):
        client = TestClient(app)
        with patch.dict(os.environ, {"AI_AGENT_SERVICE_TOKEN": "tok-3"}, clear=False):
            with patch("api.main.generate_digest", return_value={"ok": True, "summary": "Tóm tắt", "source": "llm", "payload_hash": "abc", "generated_at": "2026-12-06T00:00:00Z", "meta": {}}):
                r_dig = client.post(
                    "/v1/case/digest",
                    headers={"X-AI-Agent-Token": "tok-3"},
                    json={"contract_version": "v1", "overview": {"case_id": "IMP-2026-0001"}},
                )
                self.assertEqual(r_dig.status_code, 200)
                self.assertEqual(r_dig.json()["summary"], "Tóm tắt")

            with patch("api.main.parse_contract_text", return_value={"ok": True, "fields": {"trade_type": "Import"}, "source": "llm", "error": "", "meta": {}}):
                r_onb = client.post(
                    "/v1/case/onboarding",
                    headers={"X-AI-Agent-Token": "tok-3"},
                    json={"contract_version": "v1", "raw_text": "Contract text sample over 20 chars"},
                )
                self.assertEqual(r_onb.status_code, 200)
                self.assertTrue(r_onb.json()["ok"])

            with patch("api.main.extract_entities", return_value={"ok": True, "data": {"packages": 10}, "error": "", "meta": {}}):
                r_ocr = client.post(
                    "/v1/document/ocr",
                    headers={"X-AI-Agent-Token": "tok-3"},
                    json={"contract_version": "v1", "text": "Commercial invoice sample text", "doc_code": "DOC-CI"},
                )
                self.assertEqual(r_ocr.status_code, 200)
                self.assertEqual(r_ocr.json()["data"]["packages"], 10)


            with patch("api.main.extract_entities", return_value={"ok": False, "rejected": True, "data": {}, "error": "Tài liệu không phải chứng từ XNK", "meta": {}}):
                r_ocr_rej = client.post(
                    "/v1/document/ocr",
                    headers={"X-AI-Agent-Token": "tok-3"},
                    json={"contract_version": "v1", "text": "Curriculum Vitae Nguyen Van A", "doc_code": "DOC-BL"},
                )
                self.assertEqual(r_ocr_rej.status_code, 200)
                self.assertFalse(r_ocr_rej.json()["ok"])
                self.assertTrue(r_ocr_rej.json()["rejected"])

    def test_ocr_guard_rejects_non_trade_mismatched_and_empty_documents(self):
        # 1. Non-trade document rejected
        res_non_trade = extract_entities(
            "CURRICULUM VITAE - Nguyen Van A - Software Engineer",
            doc_code="DOC-BL",
            llm_fn=lambda *a, **kw: {
                "ok": True,
                "content": json.dumps({
                    "is_trade_document": False,
                    "rejection_reason": "Đây là CV xin việc, không phải chứng từ XNK.",
                }),
            },
        )
        self.assertFalse(res_non_trade["ok"])
        self.assertTrue(res_non_trade["rejected"])
        self.assertIn("CV xin việc", res_non_trade["error"])

        # 2. Mismatched doc_type with detected_doc_type rejected
        res_mismatch = extract_entities(
            "COMMERCIAL INVOICE INV-2026-01 Total Amount USD 10,000",
            doc_code="DOC-BL",
            llm_fn=lambda *a, **kw: {
                "ok": True,
                "content": json.dumps({
                    "is_trade_document": True,
                    "matches_expected_doc_type": False,
                    "detected_doc_type": "Commercial Invoice",
                    "doc_number": "INV-2026-01",
                    "total_amount": 10000,
                }),
            },
        )
        self.assertFalse(res_mismatch["ok"])
        self.assertTrue(res_mismatch["rejected"])
        self.assertIn("Commercial Invoice", res_mismatch["error"])

        # 3. False-positive guard: matches_expected_doc_type=False WITHOUT detected_doc_type must NOT reject valid doc
        res_fp = extract_entities(
            "BILL OF LADING B/L No: BL-9988 Packages: 120 Gross Weight: 1000 kg",
            doc_code="DOC-BL",
            llm_fn=lambda *a, **kw: {
                "ok": True,
                "content": json.dumps({
                    "is_trade_document": True,
                    "matches_expected_doc_type": False,
                    "detected_doc_type": "",
                    "doc_number": "BL-9988",
                    "packages": 120,
                    "gross_weight_kg": 1000,
                }),
            },
        )
        self.assertTrue(res_fp["ok"])
        self.assertEqual(res_fp["data"]["doc_number"], "BL-9988")

        # 4. Deterministic zero-signal rejection
        res_empty = extract_entities(
            "Some vague document text with enough length to pass min chars",
            doc_code="DOC-CI",
            llm_fn=lambda *a, **kw: {
                "ok": True,
                "content": json.dumps({
                    "is_trade_document": True,
                    "matches_expected_doc_type": True,
                    "detected_doc_type": "Commercial Invoice",
                }),
            },
        )
        self.assertFalse(res_empty["ok"])
        self.assertTrue(res_empty["rejected"])
        self.assertIn("Không tìm thấy số liệu", res_empty["error"])

        # 5. Valid CI document passes with normalized fields
        res_valid = extract_entities(
            "COMMERCIAL INVOICE INV-2026-09 Total USD 25000 Containers MSKU1234567",
            doc_code="DOC-CI",
            llm_fn=lambda *a, **kw: {
                "ok": True,
                "content": json.dumps({
                    "is_trade_document": True,
                    "matches_expected_doc_type": True,
                    "detected_doc_type": "Commercial Invoice",
                    "doc_number": "INV-2026-09",
                    "packages": 50,
                    "gross_weight_kg": 2400.5,
                    "total_amount": 25000,
                    "currency": "usd",
                    "containers": ["msku1234567"],
                    "item_descriptions": ["Industrial Valves"],
                }),
            },
        )
        self.assertTrue(res_valid["ok"])
        self.assertFalse(res_valid["rejected"])
        self.assertEqual(res_valid["data"]["currency"], "USD")
        self.assertEqual(res_valid["data"]["containers"], ["MSKU1234567"])


if __name__ == "__main__":
    unittest.main()
