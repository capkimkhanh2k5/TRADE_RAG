"""Tests for Copilot Specialist Agent Dispatch across all domain specialists."""

from __future__ import annotations

import unittest

from logistics_wizard.copilot_engine.specialist_dispatch import (
    dispatch_specialist_agent,
    select_specialist_agent,
    should_override_hybrid_for_specialist,
)


class TestSpecialistDispatch(unittest.TestCase):
    def test_select_specialist_agent_routes_each_single_domain_and_guards_multi_domain(self):
        self.assertEqual(
            select_specialist_agent("Kiểm tra rủi ro DEM/DET và xin gia hạn free-time của lô IMP-2026-0001"),
            "tracking_agent",
        )
        self.assertEqual(
            select_specialist_agent("Phân tích chi phí và đề xuất phân bổ LCV cho hồ sơ IMP-2026-0001"),
            "costing_agent",
        )
        self.assertEqual(
            select_specialist_agent("Hướng xử lý hàng thiếu và biên bản ROROC khi kiểm đếm kho"),
            "warehouse_agent",
        )
        self.assertEqual(
            select_specialist_agent("Phân tích sự cố đang mở và đề xuất giao việc cho phòng ban"),
            "exception_agent",
        )
        self.assertEqual(
            select_specialist_agent("Rà soát checklist chứng từ còn thiếu theo điều kiện CIF"),
            "document_agent",
        )
        self.assertEqual(
            select_specialist_agent("Chuẩn hóa mô tả khai báo VNACCS cho các mặt hàng của hồ sơ"),
            "customs_drafter",
        )
        self.assertEqual(
            select_specialist_agent("Tóm tắt nhanh tình hình hồ sơ IMP-2026-0001 cho ban giám đốc"),
            "case_agent",
        )
        # Multi-domain question must fall back to unified orchestrator synthesis (None)
        self.assertIsNone(
            select_specialist_agent("Phân tích chi phí LCV, rủi ro DEM/DET và tình trạng kiểm đếm kho của lô này")
        )
        # Generic overview question stays on orchestrator
        self.assertIsNone(select_specialist_agent("Tình trạng hiện tại của lô IMP-2026-0001 thế nào?"))

    def test_dispatch_specialist_agent_executes_cleanly_and_sanitizes_html(self):
        trk = dispatch_specialist_agent(
            "tracking_agent",
            case_id="IMP-2026-0001",
            query="Rủi ro DEM/DET",
            deps={
                "resolve_shipment": lambda cid, atts: "SHP-01",
                "analyze_shipment_risk_ai": lambda ship: {
                    "ok": True,
                    "predictive_delay": {"predicted_delay_days": 2.0, "risk_level": "Medium"},
                    "free_time_guardian": {"message": "Còn 32 giờ free-time."},
                    "analysis_html": "<p>Cần thông quan sớm</p><script>alert(1)</script>",
                    "recommended_actions": [
                        {"urgency": "High", "owner_role": "Vận tải", "title": "Xin gia hạn DEM", "rationale": "Cận hạn"}
                    ],
                    "partner_message_draft": "Nhờ hãng tàu gia hạn thêm 3 ngày DEM.",
                    "meta": {"model": "gemini-3.8-flash-tiered", "provider": "cliproxyapi"},
                },
            },
        )
        self.assertTrue(trk["handled"])
        self.assertEqual(trk["agent_used"], "tracking_agent")
        self.assertIn("SHP-01", trk["answer_html"])
        self.assertIn("Xin gia hạn DEM", trk["answer_html"])
        self.assertIn("gia hạn thêm 3 ngày DEM", trk["answer_html"])
        self.assertNotIn("<script>", trk["answer_html"])

        cost = dispatch_specialist_agent(
            "costing_agent",
            case_id="IMP-2026-0001",
            query="Phân tích chi phí LCV",
            deps={
                "business_analyze": lambda case_id, task: {
                    "success": True,
                    "answer": "<h3>Biến động chi phí</h3><p>Chênh lệch +200 USD.</p>",
                    "business_analysis": {
                        "ai_available": True,
                        "analysis_id": "ana-01",
                        "actions": [
                            {"kind": "preview", "id": "preview:By Value", "label": "Xem trước: Theo giá trị", "rule": "By Value", "reason": "Tỷ trọng trị giá lớn"}
                        ],
                        "meta": {"model": "gemini-3.8-flash-tiered"},
                    },
                }
            },
        )
        self.assertTrue(cost["handled"])
        self.assertEqual(cost["agent_used"], "costing_agent")
        self.assertIn("Theo giá trị", str(cost["answer_html"]))
        self.assertEqual(cost["business_analysis"]["analysis_id"], "ana-01")
        self.assertEqual(trk["suggested_actions"][0]["kind"], "new_action")
        self.assertEqual(trk["suggested_actions"][0]["department"], "Logistics")

        doc = dispatch_specialist_agent(
            "document_agent",
            case_id="IMP-2026-0001",
            query="Checklist chứng từ",
            deps={
                "advise_case_document_checklist_ai": lambda cid: {
                    "ok": True,
                    "summary_html": "<p>Thiếu bảo hiểm CIF.</p>",
                    "missing_or_recommended": [
                        {"document_code": "INS", "document_name": "Insurance Policy", "priority": "Mandatory", "reason": "CIF"}
                    ],
                    "compliance_notes": ["Kiểm tra UCP 600 nếu dùng L/C."],
                }
            },
        )
        self.assertTrue(doc["handled"])
        self.assertIn("Insurance Policy", doc["answer_html"])
        self.assertEqual(doc["suggested_actions"][0]["kind"], "open_doc_checklist")
        self.assertEqual(doc["suggested_actions"][1]["kind"], "new_action")

        cus = dispatch_specialist_agent(
            "customs_drafter",
            case_id="IMP-2026-0001",
            query="Chuẩn hóa mô tả VNACCS",
            deps={
                "resolve_customs": lambda cid, atts: "CD-01",
                "draft_customs_item_description_ai": lambda declaration_name: {
                    "ok": True,
                    "items": [
                        {
                            "item_code": "ITM-01",
                            "commercial_name": "AC 24000BTU",
                            "standardized_description_vi": "Máy điều hòa công nghiệp 24000 BTU, mới 100%",
                            "missing_attributes": ["Model"],
                            "specialized_inspection_flags": ["Hiệu suất năng lượng"],
                        }
                    ],
                    "compliance_reminder": "Chuyên viên tự rà soát.",
                },
            },
        )
        self.assertTrue(cus["handled"])
        self.assertIn("Máy điều hòa công nghiệp", cus["answer_html"])
        self.assertEqual(cus["suggested_actions"][0]["kind"], "open_customs_draft")

        dig = dispatch_specialist_agent(
            "case_agent",
            case_id="IMP-2026-0001",
            query="Tóm tắt nhanh",
            deps={
                "get_overview": lambda cid: {"case_id": cid},
                "generate_case_digest": lambda ov: {"ok": True, "summary": "Hồ sơ đang ở giai đoạn Hải quan."},
            },
        )
        self.assertTrue(dig["handled"])
        self.assertIn("Hồ sơ đang ở giai đoạn Hải quan", dig["answer_html"])

    def test_dispatch_returns_unhandled_for_missing_prereq_or_failure(self):
        missing = dispatch_specialist_agent(
            "tracking_agent",
            case_id="IMP-2026-0001",
            query="DEM/DET",
            deps={"resolve_shipment": lambda cid, atts: None},
        )
        self.assertFalse(missing["handled"])

        boom = dispatch_specialist_agent(
            "document_agent",
            case_id="IMP-2026-0001",
            query="Checklist",
            deps={"advise_case_document_checklist_ai": lambda cid: (_ for _ in ()).throw(RuntimeError("down"))},
        )
        self.assertFalse(boom["handled"])

    def test_should_override_hybrid_for_pure_erp_specialists_but_not_legal_hs(self):
        self.assertTrue(
            should_override_hybrid_for_specialist(
                "Chuẩn hóa mô tả khai báo VNACCS cho các mặt hàng của hồ sơ IMP-2026-0004",
                "customs_drafter",
            )
        )
        self.assertTrue(
            should_override_hybrid_for_specialist(
                "Rà soát checklist chứng từ theo điều kiện CIF của IMP-2026-0005",
                "document_agent",
            )
        )
        self.assertFalse(
            should_override_hybrid_for_specialist(
                "Chuẩn hóa mô tả và tra cứu mã HS kèm thuế suất nhập khẩu theo biểu thuế cho IMP-2026-0004",
                "customs_drafter",
            )
        )
        self.assertFalse(
            should_override_hybrid_for_specialist(
                "Chuẩn hóa mô tả khai báo VNACCS",
                None,
            )
        )


if __name__ == "__main__":
    unittest.main()
