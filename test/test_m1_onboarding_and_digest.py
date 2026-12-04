import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = ROOT / "apps" / "logistics_wizard"
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from logistics_wizard import hooks
from logistics_wizard.trade_case_ai import (
    extract_text_from_contract_bytes,
    generate_executive_case_digest,
    parse_contract_to_trade_case_fields,
)


class TestM1OnboardingAndDigest(unittest.TestCase):
    def setUp(self):
        self.fixture_path = ROOT / "test" / "fixtures" / "sample_import_contract.txt"
        self.contract_text = self.fixture_path.read_text(encoding="utf-8")

    def test_extract_text_from_contract_bytes(self):
        extracted = extract_text_from_contract_bytes(self.contract_text.encode("utf-8"), "sample_import_contract.txt")
        self.assertIn("SC-2026-8899", extracted)
        self.assertIn("CIF", extracted)

        with self.assertRaises(ValueError):
            extract_text_from_contract_bytes(b"", "empty.txt")

        with self.assertRaises(ValueError):
            extract_text_from_contract_bytes(b"\x00\x01\x02", "binary.xlsx")

        with self.assertRaises(ValueError):
            extract_text_from_contract_bytes(b"a" * (5 * 1024 * 1024 + 1), "huge.txt")

    def test_smart_case_onboarding_with_mock_llm_and_normalization(self):
        def mock_llm(messages, json_mode=False, fast=True):
            payload = {
                "trade_type": "import",
                "partner_name": "Tokyo Precision Instruments Inc.",
                "contract_no": "SC-2026-8899",
                "incoterm": "cif",
                "shipping_mode": "air",
                "origin_port": "Tokyo Narita (NRT)",
                "destination_port": "Hanoi Noi Bai (HAN)",
                "origin_country": "Japan",
                "destination_country": "Vietnam",
                "currency": "usd",
                "order_amount": "45000",
                "payment_terms": "100% L/C at sight",
                "expected_items": [{"item_name": "Optical Measuring Instruments", "qty": 20, "uom": "Unit", "amount": 45000}],
                "confidence": 0.94,
            }
            return {"ok": True, "content": json.dumps(payload), "model": "mock-llm"}

        res = parse_contract_to_trade_case_fields(self.contract_text, llm_fn=mock_llm)
        self.assertTrue(res["ok"])
        f = res["fields"]
        self.assertEqual(f["trade_type"], "Import")
        self.assertEqual(f["incoterm"], "CIF")
        self.assertEqual(f["shipping_mode"], "Air")
        self.assertEqual(f["currency"], "USD")
        self.assertEqual(f["order_amount"], 45000.0)
        self.assertEqual(f["partner_name"], "Tokyo Precision Instruments Inc.")

    def test_smart_case_onboarding_handles_short_text_and_llm_failure(self):
        res_short = parse_contract_to_trade_case_fields("too short")
        self.assertFalse(res_short["ok"])
        self.assertEqual(res_short["source"], "validation")

        def fail_llm(messages, json_mode=False, fast=True):
            return {"ok": False, "error": "CLIProxyAPI offline"}

        res_err = parse_contract_to_trade_case_fields(self.contract_text, llm_fn=fail_llm)
        self.assertFalse(res_err["ok"])
        self.assertEqual(res_err["source"], "llm_error")

    def test_executive_case_digest_llm_cache_and_fallback(self):
        overview = {
            "case_id": "IMP-2026-00012",
            "header": {"case_id": "IMP-2026-00012", "trade_type": "Import", "health": "Attention"},
            "lifecycle": {"current_stage": "Customs"},
            "shipment_summary": {"delay_days": 2, "status": "Delayed"},
            "document_readiness": {"percentage": 80.0, "missing_urgent": [{"code": "DOC-CO", "name": "C/O Form E"}]},
            "customs_readiness": {"status": "PREPARING", "clearance_status": "NOT CLEARED"},
            "cost_summary": {"variance_pct": 7.9},
            "open_exceptions": [{"name": "EX-01"}],
        }
        calls = {"count": 0}
        cache = {}

        def mock_llm(messages, json_mode=False, fast=True):
            calls["count"] += 1
            return {"ok": True, "content": "Lô IMP-2026-00012 đang ở bước Hải quan, tàu trễ 2 ngày và thiếu C/O Form E."}

        d1 = generate_executive_case_digest(overview, llm_fn=mock_llm, cache=cache)
        self.assertEqual(d1["source"], "llm")
        self.assertEqual(calls["count"], 1)

        # Second call with identical state must hit cache without calling LLM
        d2 = generate_executive_case_digest(overview, llm_fn=mock_llm, cache=cache)
        self.assertEqual(d2["source"], "cache")
        self.assertEqual(calls["count"], 1)

        # Fallback when LLM is unavailable
        def down_llm(messages, json_mode=False, fast=True):
            raise RuntimeError("Connection refused")

        d3 = generate_executive_case_digest(overview, llm_fn=down_llm, cache={})
        self.assertEqual(d3["source"], "rule_fallback")
        self.assertIn("IMP-2026-00012", d3["summary"])
        self.assertIn("C/O Form E", d3["summary"])
        self.assertIn("7.9%", d3["summary"])

    def test_hooks_registers_trade_case_js(self):
        self.assertIn("Trade Case", hooks.doctype_js)
        js_path = ROOT / "apps" / "logistics_wizard" / "logistics_wizard" / hooks.doctype_js["Trade Case"]
        self.assertTrue(js_path.is_file())


if __name__ == "__main__":
    unittest.main()
