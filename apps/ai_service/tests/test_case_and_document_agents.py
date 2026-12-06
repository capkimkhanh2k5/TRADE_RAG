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


if __name__ == "__main__":
    unittest.main()
