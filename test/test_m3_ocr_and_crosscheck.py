import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = ROOT / "apps" / "logistics_wizard"
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from logistics_wizard import hooks
from logistics_wizard.document_engine.ocr_and_crosscheck import (
    extract_document_entities,
    run_three_way_cross_check,
)


class TestM3OcrAndCrossCheck(unittest.TestCase):
    def test_trade_document_schema_and_hooks(self):
        schema_path = APP_ROOT / "logistics_wizard" / "doctype" / "trade_document" / "trade_document.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        fieldnames = {f["fieldname"] for f in schema.get("fields", [])}
        for col in ("ocr_status", "cross_check_status", "cross_check_summary", "ocr_extracted_json"):
            self.assertIn(col, fieldnames)

        self.assertIn("Trade Document", hooks.doctype_js)
        js_path = APP_ROOT / "logistics_wizard" / hooks.doctype_js["Trade Document"]
        self.assertTrue(js_path.is_file())

    def test_extract_document_entities_with_mock_llm_and_errors(self):
        inv_text = (ROOT / "test" / "fixtures" / "sample_invoice.txt").read_text(encoding="utf-8")

        def mock_llm(messages, json_mode=False, fast=True):
            return {
                "ok": True,
                "content": json.dumps(
                    {
                        "doc_number": "INV-2026-0099",
                        "packages": "10",
                        "gross_weight_kg": "1,250.00",
                        "net_weight_kg": 1200,
                        "volume_cbm": None,
                        "total_amount": 45000,
                        "currency": "usd",
                        "containers": [],
                        "seals": [],
                        "item_descriptions": ["Optical Measuring Instruments"],
                    }
                ),
                "model": "mock-llm",
            }

        res = extract_document_entities(inv_text.encode("utf-8"), doc_code="DOC-CI", filename="sample_invoice.txt", llm_fn=mock_llm)
        self.assertTrue(res["ok"])
        self.assertEqual(res["data"]["packages"], 10)
        self.assertEqual(res["data"]["gross_weight_kg"], 1250.0)
        self.assertEqual(res["data"]["currency"], "USD")

        # Short text & LLM failure
        self.assertFalse(extract_document_entities("short", doc_code="DOC-CI")["ok"])
        self.assertFalse(
            extract_document_entities(inv_text, doc_code="DOC-CI", llm_fn=lambda *a, **kw: {"ok": False, "error": "offline"})["ok"]
        )

    def test_three_way_cross_check_match_mismatch_and_insufficient(self):
        po = {"order_amount": 45000.0, "currency": "USD"}
        ci = {"packages": 10, "gross_weight_kg": 1250.0, "net_weight_kg": 1200.0, "total_amount": 45000.0, "currency": "USD"}
        pl = {"packages": 10, "gross_weight_kg": 1250.0, "net_weight_kg": 1200.0, "volume_cbm": 4.5, "containers": ["MSKU1234567"]}
        bl = {"packages": 10, "gross_weight_kg": 1250.0, "volume_cbm": 4.5, "containers": ["MSKU1234567"]}

        res_ok = run_three_way_cross_check(po, {"DOC-CI": ci, "DOC-PL": pl, "DOC-BL": bl})
        self.assertEqual(res_ok["status"], "Matched")
        self.assertEqual(len(res_ok["mismatches"]), 0)

        # Tolerance test: 1254 vs 1250 (0.32% <= 0.5% tolerance) -> still Matched
        bl_tol = dict(bl, gross_weight_kg=1254.0)
        res_tol = run_three_way_cross_check(po, {"DOC-CI": ci, "DOC-PL": pl, "DOC-BL": bl_tol})
        self.assertEqual(res_tol["status"], "Matched")

        # Mismatch test: B/L weight differs by 50kg, packages 9 vs 10, container mismatch
        bl_bad = {"packages": 9, "gross_weight_kg": 1300.0, "volume_cbm": 4.5, "containers": ["MSKU9999999"]}
        res_bad = run_three_way_cross_check(po, {"DOC-CI": ci, "DOC-PL": pl, "DOC-BL": bl_bad})
        self.assertEqual(res_bad["status"], "Mismatch")
        self.assertGreaterEqual(len(res_bad["mismatches"]), 3)

        # Insufficient data
        res_empty = run_three_way_cross_check(po, {})
        self.assertEqual(res_empty["status"], "Insufficient Data")


if __name__ == "__main__":
    unittest.main()
