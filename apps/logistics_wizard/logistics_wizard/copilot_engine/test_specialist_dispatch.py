"""Pure-Python unit tests for Multi-Agent specialist selection and 3-phase parallel dispatch."""

from __future__ import annotations

import sys
import threading
import time
import unittest
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[2]
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from logistics_wizard.copilot_engine.specialist_dispatch import (  # noqa: E402
    dispatch_multi_specialists,
    dispatch_specialist_agent,
    select_specialist_agent,
    select_specialist_agents,
    should_override_hybrid_for_specialist,
)


class TestSpecialistDispatch(unittest.TestCase):
    def test_select_specialist_agents_ranges_and_cap(self):
        # 0 match for general summary
        self.assertEqual(select_specialist_agents("Tình trạng hồ sơ IMP-2026-0001 thế nào?"), [])
        self.assertIsNone(select_specialist_agent("Tình trạng hồ sơ IMP-2026-0001 thế nào?"))

        # 1 match
        one = select_specialist_agents("Phân tích rủi ro DEM/DET của IMP-2026-0001")
        self.assertEqual(one, ["tracking_agent"])
        self.assertEqual(select_specialist_agent("Phân tích rủi ro DEM/DET của IMP-2026-0001"), "tracking_agent")

        # 2 matches
        two = select_specialist_agents("Kiểm tra DEM/DET và đề xuất phương án phân bổ LCV cho IMP-2026-0001")
        self.assertEqual(two, ["tracking_agent", "costing_agent"])
        self.assertIsNone(select_specialist_agent("Kiểm tra DEM/DET và đề xuất phương án phân bổ LCV cho IMP-2026-0001"))

        # 3 matches
        three = select_specialist_agents(
            "Phân tích rủi ro DEM/DET, đề xuất phương án phân bổ chi phí LCV và rà soát chứng từ còn thiếu cho IMP-2026-0001"
        )
        self.assertEqual(three, ["tracking_agent", "document_agent", "costing_agent"])

        # >3 matches capped at 3
        four_q = (
            "Phân tích DEM/DET, phân bổ LCV, rà soát chứng từ thiếu, kiểm đếm chênh lệch kho "
            "và phân tích sự cố của IMP-2026-0001"
        )
        capped = select_specialist_agents(four_q, max_agents=3)
        self.assertEqual(len(capped), 3)
        self.assertEqual(capped, ["tracking_agent", "document_agent", "costing_agent"])

        # Hybrid override check
        self.assertTrue(should_override_hybrid_for_specialist("Kiểm tra DEM/DET và LCV", ["tracking_agent", "costing_agent"]))
        self.assertFalse(should_override_hybrid_for_specialist("Kiểm tra DEM/DET và áp mã HS", ["tracking_agent"]))

    def test_dispatch_multi_specialists_parallel_and_thread_safety(self):
        main_tid = threading.get_ident()
        worker_tids = []
        synth_calls = []

        def fake_tracking(ship):
            worker_tids.append(("tracking", threading.get_ident()))
            time.sleep(0.05)
            return {
                "ok": True,
                "analysis_html": "<p>Cảnh báo DEM/DET 2 ngày.</p>",
                "risk_summary": "Nguy cơ trễ 2 ngày",
                "recommended_actions": [{"title": "Xin gia hạn free time", "owner_role": "Logistics", "urgency": "High"}],
                "partner_message_draft": "Dear Carrier, please extend DEM/DET.",
                "meta": {"model": "gemini-3.8-flash-tiered"},
            }

        def fake_business(*, case_id, task):
            worker_tids.append((task, threading.get_ident()))
            time.sleep(0.05)
            return {
                "success": True,
                "business_analysis": {
                    "ai_available": True,
                    "analysis_id": f"aid-{task}",
                    "actions": [
                        {"id": "preview:By Value", "kind": "preview", "label": "Xem trước: Theo giá trị", "rule": "By Value", "reason": "Hợp lý"}
                    ],
                    "meta": {"model": "gemini-3.8-flash-tiered"},
                },
                "answer": "<p>Đề xuất phân bổ LCV theo giá trị.</p>",
            }

        def fake_doc(case_id):
            worker_tids.append(("doc", threading.get_ident()))
            time.sleep(0.05)
            return {
                "ok": True,
                "summary_html": "<p>Thiếu C/O Form E.</p>",
                "missing_or_recommended": [{"priority": "Mandatory", "document_code": "CO", "document_name": "C/O Form E", "reason": "Hưởng ưu đãi"}],
                "meta": {"model": "gemini-3.8-flash-tiered"},
            }

        def fake_synth(*, branch, query, specialist_reports=None, sliding_window=None, **kw):
            synth_calls.append((branch, len(specialist_reports or [])))
            return {"ok": True, "content_html": "<h3>Báo cáo phối hợp</h3><p>Hoàn tất.</p>", "meta": {"model": "gemini-3.8-flash-tiered"}}

        res = dispatch_multi_specialists(
            ["tracking_agent", "costing_agent", "document_agent"],
            case_id="IMP-2026-0001",
            query="Phân tích DEM/DET, LCV và chứng từ",
            deps={
                "resolve_shipment": lambda cid, atts: "SHIP-001",
                "analyze_shipment_risk_ai": fake_tracking,
                "business_analyze": fake_business,
                "advise_case_document_checklist_ai": fake_doc,
                "synthesize_chat": fake_synth,
            },
        )
        self.assertTrue(res["handled"])
        self.assertEqual(res["agent_used"], "orchestrator")
        self.assertEqual(res["agents_used"], ["tracking_agent", "costing_agent", "document_agent"])
        self.assertEqual(synth_calls, [("MULTI_AGENT", 3)])
        self.assertEqual(len(res["business_analyses"]), 1)
        self.assertEqual(res["business_analysis"]["analysis_id"], "aid-cost")
        self.assertGreaterEqual(len(res["suggested_actions"]), 3)
        # Worker calls ran off main thread in parallel
        self.assertTrue(all(tid != main_tid for _, tid in worker_tids))

    def test_partial_failure_single_survivor_and_fallback_html(self):
        # Case A: 2 requested, 1 fails -> 1 survivor returns directly without synthesis
        synth_called = []
        res_single = dispatch_multi_specialists(
            ["tracking_agent", "document_agent"],
            case_id="IMP-2026-0001",
            query="DEM/DET và chứng từ",
            deps={
                "resolve_shipment": lambda cid, atts: "SHIP-001",
                "analyze_shipment_risk_ai": lambda ship: {"ok": False, "error": "timeout"},
                "advise_case_document_checklist_ai": lambda cid: {"ok": True, "summary_html": "<p>Thiếu Invoice.</p>", "missing_or_recommended": []},
                "synthesize_chat": lambda **kw: synth_called.append(True) or {"ok": True, "content_html": "<p>Unused</p>"},
            },
        )
        self.assertTrue(res_single["handled"])
        self.assertEqual(res_single["agent_used"], "document_agent")
        self.assertEqual(res_single["agents_used"], ["document_agent"])
        self.assertEqual(synth_called, [])

        # Case B: 2 succeed, synthesis fails -> deterministic fallback HTML
        res_fb = dispatch_multi_specialists(
            ["tracking_agent", "document_agent"],
            case_id="IMP-2026-0001",
            query="DEM/DET và chứng từ",
            deps={
                "resolve_shipment": lambda cid, atts: "SHIP-001",
                "analyze_shipment_risk_ai": lambda ship: {"ok": True, "analysis_html": "<p>Ship OK</p>"},
                "advise_case_document_checklist_ai": lambda cid: {"ok": True, "summary_html": "<p>Doc OK</p>", "missing_or_recommended": []},
                "synthesize_chat": lambda **kw: {"ok": False, "error": "gateway down"},
            },
        )
        self.assertTrue(res_fb["handled"])
        self.assertEqual(res_fb["agents_used"], ["tracking_agent", "document_agent"])
        self.assertIn("Vận tải", res_fb["answer_html"])
        self.assertIn("Chứng từ", res_fb["answer_html"])

        # Regression: single dispatch still works
        res_one = dispatch_specialist_agent(
            "tracking_agent",
            case_id="IMP-2026-0001",
            query="DEM/DET?",
            deps={
                "resolve_shipment": lambda cid, atts: "SHIP-001",
                "analyze_shipment_risk_ai": lambda ship: {"ok": True, "analysis_html": "<p>Single OK</p>"},
            },
        )
        self.assertTrue(res_one["handled"])
        self.assertEqual(res_one["agents_used"], ["tracking_agent"])


if __name__ == "__main__":
    unittest.main()
