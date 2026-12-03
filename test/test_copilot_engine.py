"""Unit tests for the 4-branch Agentic Copilot Engine (Quyet-1.0-Small router, confidence gate, multi-turn)."""

from __future__ import annotations

import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from logistics_wizard.copilot_engine.llm_client import (
    _resolve_cliproxy_credentials,
    markdown_to_safe_html,
    parse_json_object,
)
from logistics_wizard.copilot_engine.router_client import route_query


class TestCopilotRouterAndHelpers(unittest.TestCase):
    def test_parse_json_object_handles_fenced_json(self):
        raw = '```json\n{"route": "ERP_DATA", "turn_action": "NEW_QUESTION", "confidence": 0.91}\n```'
        parsed = parse_json_object(raw)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["route"], "ERP_DATA")

    def test_markdown_to_safe_html_escapes_script_and_formats_bullets(self):
        md = "**Tổng quan:**\n- Mã `8517.62.51` <script>alert(1)</script>\n- Chênh lệch: **-70 USD**"
        out = markdown_to_safe_html(md)
        self.assertNotIn("<script>", out)
        self.assertIn("<code>8517.62.51</code>", out)
        self.assertIn("<ul><li>", out)

    @patch("logistics_wizard.copilot_engine.router_client.requests.post")
    def test_quyet_high_confidence_routes_directly_without_llm_fallback(self, mock_post):
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {
            "success": True,
            "model_id": "chinhnc/Quyet-1.0-Small",
            "elapsed_ms": 84.2,
            "turn_action": "NEW_QUESTION",
            "turn_confidence": 0.98,
            "route": "ERP_DATA",
            "route_confidence": 0.92,
            "route_probs": {"ERP_DATA": 0.92, "DIRECT_CHAT": 0.05},
            "needs_llm_fallback": False,
            "sub_tools": {"need_costing": True, "need_tracking": False, "need_docs_customs": False},
        }
        mock_post.return_value = resp

        res = route_query(
            message="Phân tích chi phí Landed Cost của hồ sơ IMP-2026-0001",
            case_id="IMP-2026-0001",
            working_state={},
            recent_turns=[],
        )
        self.assertEqual(res["route"], "ERP_DATA")
        self.assertFalse(res["fallback_used"])
        self.assertTrue(res["sub_tools"]["need_costing"])

    @patch("logistics_wizard.copilot_engine.router_client._llm_gate_fallback")
    @patch("logistics_wizard.copilot_engine.router_client.requests.post")
    def test_quyet_low_confidence_triggers_llm_confidence_gate(self, mock_post, mock_llm_fb):
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {
            "success": True,
            "model_id": "chinhnc/Quyet-1.0-Small",
            "elapsed_ms": 95.0,
            "turn_action": "NEW_QUESTION",
            "route": "DIRECT_CHAT",
            "route_confidence": 0.51,
            "route_probs": {"DIRECT_CHAT": 0.51, "HYBRID_ERP_RAG": 0.44},
            "needs_llm_fallback": True,
            "sub_tools": {"need_costing": False, "need_tracking": False, "need_docs_customs": False},
        }
        mock_post.return_value = resp
        mock_llm_fb.return_value = {
            "router_engine": "llm_gate(cliproxyapi/gemini-3.5-flash-lite)",
            "turn_action": "NEW_QUESTION",
            "turn_confidence": 0.91,
            "route": "HYBRID_ERP_RAG",
            "route_confidence": 0.91,
            "route_probs": {"HYBRID_ERP_RAG": 0.91},
            "sub_tools": {"need_costing": True, "need_tracking": True, "need_docs_customs": True},
            "fallback_used": True,
            "elapsed_ms": 0.0,
        }

        res = route_query(
            message="Xem lại hồ sơ IMP-2026-0002 giúp tôi xem có vướng mã HS hay chi phí gì không",
            case_id="IMP-2026-0002",
            working_state={},
            recent_turns=[],
        )
        mock_llm_fb.assert_called_once()
        self.assertEqual(res["route"], "HYBRID_ERP_RAG")
        self.assertTrue(res["fallback_used"])

    @patch("logistics_wizard.copilot_engine.router_client._llm_gate_fallback", return_value=None)
    @patch("logistics_wizard.copilot_engine.router_client.requests.post", side_effect=ConnectionError("down"))
    def test_router_down_falls_back_to_heuristic_safely(self, _mock_post, _mock_llm):
        res_hybrid = route_query(
            message="Hồ sơ IMP-2026-0002 đang ở cảng nào và áp mã HS gì theo Thông tư 31?",
            case_id="IMP-2026-0002",
            working_state={},
            recent_turns=[],
        )
        self.assertEqual(res_hybrid["route"], "HYBRID_ERP_RAG")
        self.assertTrue(res_hybrid["sub_tools"]["need_tracking"])

        res_followup = route_query(
            message="Nó dùng sóng 5G hoạt động độc lập",
            case_id="IMP-2026-0002",
            working_state={
                "active_question": "Phân loại mã HS cho bộ định tuyến mạng",
                "pending_questions": ["Thiết bị gắn máy tính 84.71 hay phát sóng 5G độc lập?"],
            },
            recent_turns=[],
        )
        self.assertEqual(res_followup["turn_action"], "FOLLOW_UP")
        self.assertEqual(res_followup["route"], "DEEP_RAG")

    def test_fast_llm_mode_prioritizes_fast_model_over_heavy_deep_rag_model(self):
        env_patch = {
            "CLIPROXYAPI_MODEL": "gemini-3.8-flash-high",
            "CLIPROXYAPI_FALLBACK_MODEL": "gpt-oss-120b-medium",
            "COPILOT_FAST_LLM_MODEL": "gemini-3.1-flash-lite",
            "COPILOT_FAST_LLM_FALLBACK_MODEL": "gemini-3-flash",
        }
        with patch.dict(os.environ, env_patch, clear=False):
            _, _, fast_models = _resolve_cliproxy_credentials(fast=True)
            _, _, deep_models = _resolve_cliproxy_credentials(fast=False)
        self.assertEqual(fast_models[0], "gemini-3.1-flash-lite")
        self.assertEqual(fast_models[1], "gemini-3-flash")
        self.assertEqual(deep_models[0], "gemini-3.8-flash-high")

    def test_save_turn_retries_on_mariadb_1020_error(self):
        fake_frappe = types.ModuleType("frappe")
        fake_frappe.db = MagicMock()
        fake_frappe.db.exists.return_value = True
        fake_frappe.session = types.SimpleNamespace(user="Administrator")
        fake_utils = types.ModuleType("frappe.utils")
        fake_utils.now_datetime = lambda: "2026-11-29 21:00:00"
        fake_frappe.utils = fake_utils

        first_doc = MagicMock()
        first_doc.name = "COPS-2026-00001"
        first_doc.trade_case = "IMP-2026-0001"
        first_doc.messages = []
        first_doc.flags = types.SimpleNamespace()
        first_doc.save.side_effect = RuntimeError(
            '(1020, "Record has changed since last read in table \'tabAI Copilot Session\'")'
        )

        second_doc = MagicMock()
        second_doc.name = "COPS-2026-00001"
        second_doc.trade_case = "IMP-2026-0001"
        second_doc.messages = []
        second_doc.flags = types.SimpleNamespace()

        fake_frappe.get_doc = MagicMock(side_effect=[first_doc, second_doc])

        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import importlib
            import logistics_wizard.copilot_engine.session_store as ss

            importlib.reload(ss)
            saved_name = ss.save_turn(
                types.SimpleNamespace(name="COPS-2026-00001", trade_case="IMP-2026-0001", user="Administrator"),
                user_message="Test",
                assistant_html="<p>OK</p>",
                route_used="DIRECT_CHAT",
                confidence=0.95,
                turn_action="NEW_QUESTION",
                thinking="step 1",
                sources=[],
                working_state={"active_question": "Test", "supplements": [], "pending_questions": [], "last_facts": {}},
            )
        self.assertEqual(saved_name, "COPS-2026-00001")
        fake_frappe.db.rollback.assert_called_once()
        second_doc.save.assert_called_once_with(ignore_permissions=True)

    def test_create_and_reset_session_reuse_empty_session_without_duplicates(self):
        fake_frappe = types.ModuleType("frappe")
        fake_frappe.db = MagicMock()
        fake_frappe.db.exists.return_value = False
        fake_frappe.db.sql.return_value = [{"name": "COPS-EMPTY-1"}, {"name": "COPS-EMPTY-2"}]
        fake_frappe.session = types.SimpleNamespace(user="Administrator")
        fake_utils = types.ModuleType("frappe.utils")
        fake_utils.now_datetime = lambda: "2026-12-03 11:20:00"
        fake_frappe.utils = fake_utils

        reused_doc = MagicMock()
        reused_doc.name = "COPS-EMPTY-1"
        reused_doc.flags = types.SimpleNamespace()
        fake_frappe.get_doc = MagicMock(return_value=reused_doc)
        fake_frappe.delete_doc = MagicMock()

        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import importlib
            import logistics_wizard.copilot_engine.session_store as ss

            importlib.reload(ss)
            doc = ss.create_new_session(case_id=None, user="Administrator")

        self.assertEqual(doc.name, "COPS-EMPTY-1")
        reused_doc.save.assert_called_once_with(ignore_permissions=True)
        fake_frappe.delete_doc.assert_called_once_with(
            "AI Copilot Session", "COPS-EMPTY-2", ignore_permissions=True, force=True
        )

    def test_get_or_create_session_respects_create_if_missing_false(self):
        fake_frappe = types.ModuleType("frappe")
        fake_frappe.db = MagicMock()
        fake_frappe.db.exists.return_value = False
        fake_frappe.db.get_value.return_value = None
        fake_frappe.get_doc = MagicMock()
        fake_frappe.session = types.SimpleNamespace(user="Administrator")
        fake_utils = types.ModuleType("frappe.utils")
        fake_utils.now_datetime = lambda: "2026-12-03 11:20:00"
        fake_frappe.utils = fake_utils

        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import importlib
            import logistics_wizard.copilot_engine.session_store as ss

            importlib.reload(ss)
            res = ss.get_or_create_session(case_id=None, session_id=None, user="Administrator", create_if_missing=False)

        self.assertIsNone(res)
        fake_frappe.get_doc.assert_not_called()

    def test_list_sessions_excludes_empty_sessions_in_sql(self):
        fake_frappe = types.ModuleType("frappe")
        fake_frappe.db = MagicMock()
        fake_frappe.db.sql.return_value = []
        fake_frappe.session = types.SimpleNamespace(user="Administrator")
        fake_utils = types.ModuleType("frappe.utils")
        fake_utils.now_datetime = lambda: "2026-12-03 11:20:00"
        fake_frappe.utils = fake_utils

        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import importlib
            import logistics_wizard.copilot_engine.session_store as ss

            importlib.reload(ss)
            ss.list_sessions(user="Administrator")

        sql_arg = fake_frappe.db.sql.call_args[0][0]
        self.assertIn("HAVING COUNT(m.name) > 0", sql_arg)
        self.assertNotIn("OR s.status = 'Active'", sql_arg)

    def test_popup_css_complies_with_purple_ban(self):
        import re

        css_path = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                "apps",
                "logistics_wizard",
                "logistics_wizard",
                "public",
                "css",
                "unified_logistics_hub.bundle.css",
            )
        )
        with open(css_path, "r", encoding="utf-8") as f:
            content = f.read()
        marker = "/* EMBEDDED POPUP CHATBOT WIDGET STYLES */"
        popup_css = content.split(marker, 1)[1] if marker in content else content
        clean_css = re.sub(r"/\*[\s\S]*?\*/", "", popup_css)
        forbidden = re.compile(r"\b(purple|violet|magenta|indigo|plum|fuchsia)\b", re.IGNORECASE)
        self.assertEqual(forbidden.findall(clean_css), [])

    def test_format_deep_rag_html_supports_4_6_8_digit_recommendation_banners(self):
        fake_frappe = types.ModuleType("frappe")
        fake_frappe.publish_realtime = MagicMock()
        fake_frappe.cache = MagicMock()
        fake_frappe.db = MagicMock()
        fake_frappe.session = types.SimpleNamespace(user="Administrator")
        fake_utils = types.ModuleType("frappe.utils")
        fake_utils.now_datetime = lambda: "2026-12-03 13:30:00"
        fake_frappe.utils = fake_utils

        with patch.dict(sys.modules, {"frappe": fake_frappe, "frappe.utils": fake_utils}):
            import importlib
            import logistics_wizard.copilot_engine.orchestrator as orch

            importlib.reload(orch)
            with patch.object(orch, "_compare_hs_candidates", return_value={}):
                html_8 = orch._format_deep_rag_html(
                    {
                        "status": "RECOMMENDATION",
                        "recommended_hs_code": "87038098",
                        "answer_text": "Mã HS 8 số đề xuất: 87038098.",
                        "hs_candidates": [
                            {"hs_code": "87038098", "description": "Loại khác"},
                            {"hs_code": "87038018", "description": "Dạng CKD"},
                        ],
                        "sources": [],
                    }
                )
                self.assertIn("Mã HS 8 chữ số đề xuất tham khảo:", html_8)
                self.assertIn("8703.80.98", html_8)
                self.assertIn("lw-hs-compare-list", html_8)

                html_6 = orch._format_deep_rag_html(
                    {
                        "status": "RECOMMENDATION",
                        "recommended_hs_code": "870380",
                        "answer_text": "Mã HS 6 số đề xuất: 870380.",
                        "hs_candidates": [{"hs_code": "87038098", "description": "Loại khác"}],
                        "sources": [],
                    }
                )
                self.assertIn("Phân nhóm HS 6 chữ số đề xuất tham khảo:", html_6)
                self.assertIn("8703.80", html_6)
                self.assertNotIn("lw-hs-compare-list", html_6)

                html_4 = orch._format_deep_rag_html(
                    {
                        "status": "RECOMMENDATION",
                        "recommended_hs_code": "7117",
                        "answer_text": "Mã HS 4 số đề xuất: 7117.",
                        "hs_candidates": [{"hs_code": "71171990", "description": "Bộ phận"}],
                        "sources": [],
                    }
                )
                self.assertIn("Nhóm HS 4 chữ số đề xuất tham khảo:", html_4)
                self.assertIn("71.17", html_4)
                self.assertNotIn("lw-hs-compare-list", html_4)

    @patch("logistics_wizard.copilot_engine.router_client._llm_gate_fallback")
    @patch("logistics_wizard.copilot_engine.router_client.requests.post")
    def test_ungrounded_hybrid_route_without_case_or_subtools_triggers_gate(self, mock_post, mock_llm_fb):
        # Reproduce Q8 where Quyet returns HYBRID_ERP_RAG (0.7328 > 0.70) while case_id=None and all ERP sub_tools=False
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {
            "success": True,
            "model_id": "chinhnc/Quyet-1.0-Small",
            "elapsed_ms": 626.0,
            "turn_action": "NEW_QUESTION",
            "turn_confidence": 1.0,
            "route": "HYBRID_ERP_RAG",
            "route_confidence": 0.7328,
            "route_probs": {"DEEP_RAG": 0.23, "HYBRID_ERP_RAG": 0.7328},
            "needs_llm_fallback": False,
            "sub_tools": {"need_costing": False, "need_tracking": False, "need_docs_customs": False},
        }
        mock_post.return_value = resp
        mock_llm_fb.return_value = {
            "router_engine": "llm_gate(cliproxyapi/gemini-3.5-flash-lite)",
            "turn_action": "NEW_QUESTION",
            "turn_confidence": 0.98,
            "route": "DEEP_RAG",
            "route_confidence": 0.98,
            "route_probs": {"DEEP_RAG": 0.98},
            "sub_tools": {"need_costing": False, "need_tracking": False, "need_docs_customs": False},
            "fallback_used": True,
            "elapsed_ms": 500.0,
        }

        res = route_query(
            message="Hai chiếc nhẫn hoàn chỉnh vàng 18K vs thép mạ điện vàng thuộc nhóm HS nào?",
            case_id=None,
            working_state={},
            recent_turns=[],
        )
        self.assertEqual(res["route"], "DEEP_RAG")
        self.assertTrue(res["fallback_used"])
        mock_llm_fb.assert_called_once()

    def test_resolve_case_id_from_query_disallows_latest_fallback_for_hybrid_when_requested(self):
        fake_frappe = types.ModuleType("frappe")
        fake_frappe.db = MagicMock()
        fake_frappe.db.exists.return_value = False
        fake_frappe.db.get_value.return_value = "TC-2026-00010"

        with patch.dict(sys.modules, {"frappe": fake_frappe}):
            import importlib
            import logistics_wizard.copilot_engine.erp_tools as et

            importlib.reload(et)
            self.assertIsNone(
                et.resolve_case_id_from_query("Nhẫn vàng 18K thuộc nhóm HS nào?", None, allow_default_latest=False)
            )
            self.assertEqual(
                et.resolve_case_id_from_query("Kiểm tra chi phí hồ sơ gần nhất", None, allow_default_latest=True),
                "TC-2026-00010",
            )


if __name__ == "__main__":
    unittest.main()
