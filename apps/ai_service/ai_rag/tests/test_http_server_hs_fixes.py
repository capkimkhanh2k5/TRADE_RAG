"""Unit tests for P0/P1 fixes in rag.api.http_server (recommended_hs resolution & tiered leaf-8 expansion)."""

from __future__ import annotations

import unittest
from collections import defaultdict

from rag.api.http_server import (
    _ensure_leaf8_candidates_in_result,
    _plan_requires_leaf8,
    _resolve_recommended_hs,
)


class _DummyGraph:
    def __init__(self):
        self.nodes = {}
        self.records = {}
        self.children = defaultdict(set)
        self.contexts = defaultdict(set)
        self._ancestors = defaultdict(list)

    def ancestors(self, node_id: str):
        return list(self._ancestors.get(node_id, []))


class TestHttpServerHsFixes(unittest.TestCase):
    def test_resolve_recommended_hs_reads_suggested_hs_code_and_ignores_unrelated_fallback(self):
        # Reproduces Probe 4 where LLM verified 87038098 in suggested_hs_code while hs_candidates[0] was 87024010
        self.assertEqual(
            _resolve_recommended_hs("RECOMMENDATION", {"suggested_hs_code": "87038098", "answer": "..."}),
            "87038098",
        )
        # Never coerce 4/6-digit codes into 8-digit leaves
        self.assertEqual(
            _resolve_recommended_hs("RECOMMENDATION", {"suggested_hs_code": "8703.80"}),
            "870380",
        )
        self.assertEqual(
            _resolve_recommended_hs("RECOMMENDATION", {"suggested_hs_code": "71.17"}),
            "7117",
        )
        # Empty suggested_hs_code must stay None (no fallback to hs_candidates[0])
        self.assertIsNone(
            _resolve_recommended_hs("RECOMMENDATION", {"suggested_hs_code": "", "answer": "..."})
        )
        # Non-RECOMMENDATION statuses never emit recommended_hs_code
        for st in ("ANSWERED", "MISSING_PRODUCT_INFO", "REQUIRES_REVIEW", "INSUFFICIENT_LEGAL_EVIDENCE"):
            self.assertIsNone(
                _resolve_recommended_hs(st, {"suggested_hs_code": "87038098"})
            )

    def test_plan_requires_leaf8_respects_4_6_digit_and_qa_goals(self):
        self.assertFalse(_plan_requires_leaf8({"request": {"objectives": [{"kind": "CLASSIFY", "level": 4}]}}, "Nhóm nào?"))
        self.assertFalse(_plan_requires_leaf8({"request": {"objectives": [{"kind": "COMPARE", "level": 6}]}}, "So sánh"))
        self.assertFalse(_plan_requires_leaf8({"request": {"objectives": [{"kind": "EXPLAIN", "level": 0}]}}, "Giải thích"))
        self.assertFalse(_plan_requires_leaf8(None, "Xe VF9 thuộc phân nhóm HS 6 chữ số nào?"))
        self.assertTrue(_plan_requires_leaf8({"request": {"objectives": [{"kind": "CLASSIFY", "level": 8}]}}, "Mã HS là gì?"))
        self.assertTrue(
            _plan_requires_leaf8(
                {"request": {"objectives": [{"kind": "CLASSIFY", "level": 6}, {"kind": "CLASSIFY", "level": 8}]}},
                "Phân nhóm và mã chi tiết",
            )
        )
        self.assertTrue(_plan_requires_leaf8(None, "Xe VinFast VF9 có mã HS là bao nhiêu?"))

    def test_ensure_leaf8_skips_when_plan_targets_6_digit(self):
        g = _DummyGraph()
        g.nodes["h8703"] = {"id": "h8703", "code": "8703", "source_text": "Ô tô chở người"}
        g.records["leaf1"] = {"id": "leaf1", "code": "87038098", "ahtn8": "87038098", "source_text": "Loại khác"}
        g.children["h8703"].add("leaf1")

        result = {"hs_candidates": [{"id": "h8703", "code": "8703", "score": 0.9}]}
        _ensure_leaf8_candidates_in_result(
            result,
            g,
            "VF9 thuộc phân nhóm 6 chữ số nào?",
            embedder=None,
            plan={"request": {"objectives": [{"kind": "CLASSIFY", "level": 6}]}},
        )
        self.assertEqual(len(result["hs_candidates"]), 1)

    def test_ensure_leaf8_reaches_87038098_beyond_40_leaves_and_68_leaf_cbu_branch(self):
        g = _DummyGraph()
        g.nodes["h8703"] = {"id": "h8703", "code": "8703", "source_text": "Ô tô chở người"}
        # Build >45 leaves in 870310/870321/870322 before 870380 & 870360
        for sub, desc in [
            ("870321", "Dung tích xi lanh không quá 1.000 cc"),
            ("870360", "Xe hybrid sạc điện PHEV xăng điện"),
            ("870380", "Xe chỉ sử dụng động cơ điện BEV để tạo động lực"),
        ]:
            sub_id = f"sub_{sub}"
            g.nodes[sub_id] = {"id": sub_id, "code": sub, "source_text": desc}
            g.children["h8703"].add(sub_id)
            if sub == "870321":
                for i in range(45):
                    code = f"870321{i+10:02d}"
                    lid = f"l_{code}"
                    g.records[lid] = {"id": lid, "code": code, "ahtn8": code, "source_text": "Xe động cơ đốt trong xăng"}
                    g._ancestors[lid] = [sub_id, "h8703"]
                    g.children[sub_id].add(lid)
            elif sub == "870360":
                # 68 leaves: ..11..62 CKD, ..63..98 CBU (previously truncated at 40 -> only CKD)
                for i in range(68):
                    code = "87036098" if i == 67 else f"870360{i+11:02d}"
                    lid = f"l_{code}"
                    if i < 45:
                        text = "Dạng CKD lắp ráp linh kiện rời"
                    elif code == "87036098":
                        text = "Xe plug-in hybrid PHEV xăng điện nhập khẩu nguyên chiếc CBU 7 chỗ"
                    else:
                        text = "Xe plug-in hybrid khác"
                    g.records[lid] = {"id": lid, "code": code, "ahtn8": code, "source_text": text}
                    g._ancestors[lid] = [sub_id, "h8703"]
                    g.children[sub_id].add(lid)
            else:
                for code, text in [
                    ("87038018", "Dạng CKD (SEN)"),
                    ("87038098", "Loại khác nguyên chiếc CBU động cơ điện BEV SUV"),
                ]:
                    lid = f"l_{code}"
                    g.records[lid] = {"id": lid, "code": code, "ahtn8": code, "source_text": text}
                    g._ancestors[lid] = [sub_id, "h8703"]
                    g.children[sub_id].add(lid)

        # Case A: root is 8703 (4-digit), must reach 87038098 despite 45 leaves before it
        res_ev = {"hs_candidates": [{"id": "h8703", "code": "8703", "score": 0.85}]}
        _ensure_leaf8_candidates_in_result(res_ev, g, "Xe ô tô chỉ sử dụng động cơ điện BEV nguyên chiếc CBU", embedder=None)
        ev_codes = [c.get("hs_code") or c.get("ahtn8") for c in res_ev["hs_candidates"]]
        self.assertIn("87038098", ev_codes)

        # Case B: root is 870360 (68 leaves), must reach 87036098 (index > 40)
        res_phev = {"hs_candidates": [{"id": "sub_870360", "code": "870360", "score": 0.85}]}
        _ensure_leaf8_candidates_in_result(res_phev, g, "Xe plug-in hybrid PHEV xăng điện nguyên chiếc CBU 7 chỗ", embedder=None)
        phev_codes = [c.get("hs_code") or c.get("ahtn8") for c in res_phev["hs_candidates"]]
        self.assertIn("87036098", phev_codes)

    def test_ensure_leaf8_preserves_multi_root_representation(self):
        g = _DummyGraph()
        g.nodes["h8703"] = {"id": "h8703", "code": "8703", "source_text": "Ô tô chở người"}
        for i in range(45):
            code = f"870321{i+10:02d}"
            lid = f"l_{code}"
            g.records[lid] = {"id": lid, "code": code, "ahtn8": code, "source_text": "Ô tô xăng"}
            g.children["h8703"].add(lid)

        g.nodes["h8507"] = {"id": "h8507", "code": "8507", "source_text": "Ắc quy điện lithium-ion"}
        g.records["l_85076090"] = {
            "id": "l_85076090",
            "code": "85076090",
            "ahtn8": "85076090",
            "source_text": "Bộ pin lithium-ion dùng cho xe điện",
        }
        g.children["h8507"].add("l_85076090")

        res = {
            "hs_candidates": [
                {"id": "h8703", "code": "8703", "score": 0.8},
                {"id": "h8507", "code": "8507", "score": 0.78},
            ]
        }
        _ensure_leaf8_candidates_in_result(res, g, "Bộ pin lithium-ion cho xe ô tô điện", embedder=None)
        injected_codes = {c.get("ahtn8") for c in res["hs_candidates"] if c.get("expanded_from_group")}
        self.assertIn("85076090", injected_codes)

    def test_task_run_uses_primary_model_for_product_review_and_repairs(self):
        from rag.llm.generation.task_generation import TaskRun

        calls = []

        class _FakeClient:
            def complete(self, messages, schema, **kwargs):
                calls.append(("complete", kwargs.get("model")))
                if len(calls) == 1 and kwargs.get("model") == "primary-model":
                    return {"content": '{"ok": true}', "finish_reason": "stop", "model": "primary-model"}
                return {"content": '{"ok": true}', "finish_reason": "stop", "model": kwargs.get("model")}

            def complete_aux(self, messages, schema, **kwargs):
                calls.append(("complete_aux", "aux-lite"))
                return {"content": "{bad-json", "finish_reason": "stop", "model": "aux-lite"}

        run = TaskRun(_FakeClient(), model="primary-model", allow_fallback=True, remaining=8)
        payload, decoded, errors = run.request(
            [{"role": "user", "content": "hi"}],
            {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"], "additionalProperties": False},
            lambda p: (p, []),
            "product_review",
        )
        self.assertEqual(errors, [])
        self.assertEqual(decoded, {"ok": True})
        self.assertEqual(calls, [("complete", "primary-model")])

        calls.clear()
        run2 = TaskRun(_FakeClient(), model="primary-model", allow_fallback=True, remaining=8)
        payload2, decoded2, errors2 = run2.request(
            [{"role": "user", "content": "hi"}],
            {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"], "additionalProperties": False},
            lambda p: (p, []),
            "answer_aux_test",
        )
        self.assertEqual(errors2, [])
        self.assertEqual(calls, [("complete_aux", "aux-lite"), ("complete", "primary-model")])


if __name__ == "__main__":
    unittest.main()
