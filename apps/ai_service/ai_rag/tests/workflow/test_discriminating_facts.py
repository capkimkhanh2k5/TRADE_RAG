import copy

import pytest

from rag.llm.evidence.evidence import bind_user_context
from tests.support.legacy_grounding import discriminating_fact_errors
from tests.test_conditional_candidates import conditional_fixture
from tests.test_goal_workflow import run


@pytest.mark.parametrize(
    "source,quote,valid",
    [
        ("Dạng CKD:", "Tôi cần nhập khẩu xe VinFast VF 9", False),
        ("Dạng CKD:", "Xe SUV 7 chỗ", False),
        ("Dạng CKD:", "Bộ CKD đầy đủ", True),
        ("Dạng CKD:", "Xe không phải dạng CKD", False),
        ("Dạng CKD:", "Bộ đầy đủ dưới dạng tháo rời", True),
        ("Loại nguyên chiếc:", "Xe nhập khẩu nguyên chiếc CBU", True),
        ("Loại nguyên chiếc:", "Xe không nhập nguyên chiếc CBU mà nhập CKD", False),
        ("Loại nguyên chiếc:", "Chưa biết có nhập CBU hay không", False),
    ],
)
def test_import_presentation_requires_explicit_non_hypothetical_facts(source, quote, valid):
    assert bool(discriminating_fact_errors([source], [quote], satisfied=True)) is not valid


@pytest.mark.parametrize(
    "excluding,quote,valid",
    [
        (False, "Xe có pin lithium-ion 18 kWh", False),
        (False, "Xe có thể sạc từ nguồn điện bên ngoài", True),
        (False, "Xe có khả năng sạc ngoài", True),
        (False, "Xe không có khả năng sạc ngoài", False),
        (True, "Xe không có khả năng sạc ngoài", True),
        (True, "Xe có thể cắm sạc điện bên ngoài", False),
        (False, "Chưa rõ xe có sạc ngoài hay không", False),
        (True, "Xe không phải HEV", False),
        (False, "Xe không phải PHEV", False),
    ],
)
def test_battery_capacity_does_not_prove_external_charging_and_negation_is_preserved(
    excluding, quote, valid
):
    source = (
        "Kết hợp động cơ đốt trong và động cơ điện, "
        + ("trừ loại " if excluding else "")
        + "có khả năng nạp điện từ nguồn điện bên ngoài."
    )
    assert bool(discriminating_fact_errors([source], [quote], satisfied=True)) is not valid


def test_old_presentation_quote_cannot_override_latest_correction():
    question = "Xe nguyên chiếc CBU.\n\nThông tin người dùng bổ sung ở lượt 2: Tôi đính chính, không phải CBU mà là bộ CKD đầy đủ."
    context = {"request": {"items": [{"id": "I1"}]}, "user_context": bind_user_context(question)}
    assert discriminating_fact_errors(
        ["Loại nguyên chiếc:"], ["Xe nguyên chiếc CBU"], satisfied=True, context=context
    )
    assert not discriminating_fact_errors(
        ["Dạng CKD:"], ["bộ CKD đầy đủ"], satisfied=True, context=context
    )


def test_residual_branch_cannot_be_released_by_assuming_its_ckd_peer_is_ruled_out():
    ctx, draft, good = conditional_fixture()
    for source in ctx["sources"]:
        if source["text"] == "Loại nguyên chiếc:":
            source["text"] = "Loại khác:"
    bad = copy.deepcopy(good)
    fact = next(s for s in ctx["user_context"]["statements"] if "Xe điện SUV 7 chỗ" in s["text"])
    proof = {"fact_ids": [fact["id"]], "user_quotes": ["Xe điện SUV 7 chỗ"]}
    for row in bad["reviews"]:
        review = row["review"]
        review.update(
            status="SUPPORTED", clarifications=[], reason="Xe nguyên chiếc, phù hợp nhánh đang xét."
        )
        for check in review["condition_checks"]:
            check.update(assessment="SATISFIED", **proof)
        for assessment in review["candidate_assessments"]:
            assessment.update(
                assessment="POSSIBLE"
                if assessment["code"] == row["selected_code"]
                else "RULED_OUT",
                **proof,
            )
        for branch in review["branch_checks"]:
            branch.update(assessment="KNOWN", **proof)
    out, calls = run(ctx, [draft, bad, good])
    assert len(calls) == 3 and not out["diagnostics"]
    assert out["answer"]["status"] == "MISSING_PRODUCT_INFO"
    assert not out["answer"]["suggested_hs_code"]
    assert len(out["answer"]["hs_candidates"]) == 2



def test_clarifications_merge_by_shared_source_condition_across_wordings():
    from rag.llm.evidence.evidence import merge_followups

    reviewed = {
        "attribute": "khối lượng toàn bộ",
        "question": "Hàng nặng bao nhiêu?",
        "condition_ids": ["P1"],
        "source_ids": ["source-a"],
    }
    alternate = {
        "attribute": "trọng lượng",
        "question": "Cho biết trọng lượng theo thiết kế?",
        "condition_ids": ["P1"],
        "source_ids": ["source-b"],
    }
    voltage = {"attribute": "điện áp", "question": "Điện áp định mức bao nhiêu?"}
    assert merge_followups([reviewed, alternate, voltage]) == [
        {**reviewed, "source_ids": ["source-a", "source-b"]},
        voltage,
    ]


def test_clarifications_keep_distinct_attributes_from_the_same_source():
    from rag.llm.evidence.evidence import merge_followups

    questions = [
        {"attribute": "chất liệu", "question": "Chất liệu là gì?", "source_ids": ["S1"]},
        {"attribute": "công dụng", "question": "Công dụng là gì?", "source_ids": ["S1"]},
    ]
    assert merge_followups(questions) == questions


def test_clarifications_merge_semantically_equivalent_questions_without_shared_ids():
    from rag.llm.evidence.evidence import merge_followups

    q1 = {
        "attribute": "dạng nhập khẩu",
        "question": "Xe ô tô VinFast VF 9 được nhập khẩu ở dạng linh kiện rời đồng bộ (CKD) hay dạng nguyên chiếc/loại khác?",
        "condition_ids": ["S6"],
        "source_ids": ["source-ckd"],
    }
    q2 = {
        "attribute": "trạng thái lắp ráp",
        "question": "Xe ô tô con VinFast VF 9 dự kiến nhập khẩu ở trạng thái nguyên chiếc (đã lắp ráp hoàn chỉnh) hay ở dạng bộ linh kiện rời chưa lắp ráp (CKD)?",
        "condition_ids": ["S8"],
        "source_ids": ["source-cbu"],
    }
    merged_with_anchor = merge_followups([q1, q2], item_anchor="xe ô tô con VinFast VF 9")
    assert len(merged_with_anchor) == 1
    assert merged_with_anchor[0]["condition_ids"] == ["S6", "S8"]
    assert merged_with_anchor[0]["source_ids"] == ["source-ckd", "source-cbu"]

    merged_without_anchor = merge_followups([q1, q2])
    assert len(merged_without_anchor) == 1


@pytest.mark.parametrize(
    "q1,q2",
    [
        (
            {
                "attribute": "công nghệ cán",
                "question": "Thép không gỉ 304 được cán nóng hay cán nguội?",
                "condition_ids": ["C1"],
            },
            {
                "attribute": "quy trình cán",
                "question": "Sản phẩm thép không gỉ 304 dự kiến nhập khẩu ở dạng cán nguội hay cán nóng?",
                "condition_ids": ["C2"],
            },
        ),
        (
            {
                "attribute": "loại vải",
                "question": "Áo sơ mi nam được may từ vải dệt thoi hay dệt kim?",
                "condition_ids": ["C1"],
            },
            {
                "attribute": "cấu trúc dệt",
                "question": "Vui lòng xác nhận áo sơ mi nam làm từ dệt kim hay dệt thoi?",
                "condition_ids": ["C2"],
            },
        ),
        (
            {
                "attribute": "ngưỡng tải trọng",
                "question": "Xe ô tô con VinFast VF 9 có tổng trọng lượng có tải > 5 tấn không?",
                "condition_ids": ["W1"],
            },
            {
                "attribute": "tải trọng thiết kế",
                "question": "Tổng trọng lượng có tải (GVW) của xe ô tô con VinFast VF 9 có vượt quá 5 tấn không?",
                "condition_ids": ["W2"],
            },
        ),
    ],
)
def test_clarifications_merge_equivalent_questions_across_domains(q1, q2):
    from rag.llm.evidence.evidence import merge_followups

    assert len(merge_followups([q1, q2])) == 1


@pytest.mark.parametrize(
    "anchor,q1,q2",
    [
        (
            "xe ô tô con VinFast VF 9",
            {
                "attribute": "dạng nhập khẩu",
                "question": "Xe ô tô con VinFast VF 9 nhập khẩu nguyên chiếc hay dạng CKD?",
                "condition_ids": ["S1"],
            },
            {
                "attribute": "tải trọng",
                "question": "Xe ô tô con VinFast VF 9 có tổng trọng lượng có tải toàn bộ vượt quá 5 tấn không?",
                "condition_ids": ["S2"],
            },
        ),
        (
            "Thép không gỉ 304",
            {
                "attribute": "quy trình cán",
                "question": "Thép không gỉ 304 được cán nóng hay cán nguội?",
                "condition_ids": ["C1"],
            },
            {
                "attribute": "độ dày",
                "question": "Thép không gỉ 304 có độ dày bao nhiêu mm?",
                "condition_ids": ["C2"],
            },
        ),
        (
            "Động cơ điện",
            {
                "attribute": "điện áp",
                "question": "Động cơ điện hoạt động ở điện áp bao nhiêu V?",
                "condition_ids": ["E1"],
            },
            {
                "attribute": "dòng điện",
                "question": "Động cơ điện có cường độ dòng điện định mức bao nhiêu A?",
                "condition_ids": ["E2"],
            },
        ),
        (
            "Xe gắn máy",
            {
                "attribute": "công suất",
                "question": "Xe gắn máy có công suất động cơ là bao nhiêu kW?",
                "condition_ids": ["P1"],
            },
            {
                "attribute": "dung tích",
                "question": "Xe gắn máy có dung tích xi lanh là bao nhiêu cc?",
                "condition_ids": ["P2"],
            },
        ),
    ],
)
def test_clarifications_do_not_merge_distinct_attributes_or_units(anchor, q1, q2):
    from rag.llm.evidence.evidence import merge_followups

    assert len(merge_followups([q1, q2], item_anchor=anchor)) == 2
    assert len(merge_followups([q1, q2])) == 2


def test_review_model_routes_product_review_to_low_and_escalates_on_repair(monkeypatch):
    import json
    from config.settings import CLIProxyConfig
    from rag.llm.generation.task_generation import TaskRun
    from rag.llm.providers.client import RAGClient

    cfg = CLIProxyConfig(
        api_key="fixture-key",
        model="gemini-4-hydrogen-medium",
        reasoning_effort="medium",
        review_model="gemini-4-hydrogen-low",
        review_reasoning_effort="low",
        fallback_model="gemini-3.5-flash-lite",
        fallback_reasoning_effort="low",
    )
    client = RAGClient(cfg, allow_fallback=True)
    assert client.fallback is None
    assert client.review_model == "gemini-4-hydrogen-low"

    sent_payloads = []

    def fake_request(_path, payload):
        sent_payloads.append(payload)
        attempt_idx = len(sent_payloads)
        content = (
            json.dumps({"bad": True})
            if attempt_idx == 1
            else json.dumps({"ok": True})
        )
        return {
            "model": payload["model"],
            "choices": [{"message": {"content": content}, "finish_reason": "stop"}],
        }

    monkeypatch.setattr(client.primary, "_request", fake_request)

    def checker(payload):
        if payload.get("ok"):
            return payload, []
        return None, ["Cần kiểm tra lại với mức cao hơn."]

    run = TaskRun(client, client.config.model, True, 6)
    payload, decoded, errors = run.request(
        [{"role": "user", "content": "Review candidate"}],
        {"type": "object", "properties": {"ok": {"type": "boolean"}}},
        checker,
        "product_review",
    )
    assert not errors and payload == {"ok": True} and decoded == {"ok": True}
    assert [(p["model"], p["reasoning_effort"]) for p in sent_payloads] == [
        ("gemini-4-hydrogen-low", "low"),
        ("gemini-4-hydrogen-medium", "medium"),
    ]
    assert run.model == "gemini-4-hydrogen-medium"


def test_quote_normalization_does_not_attach_unrelated_user_facts_or_sources():
    from rag.llm.generation.task_generation import _canonical_quotes

    facts = {"user_context": {"statements": [{"id": "U1", "text": "Hàng mới 100%."}]}}
    check = {"assessment": "SATISFIED", "code": "1001", "fact_ids": [], "evidence_ids": []}
    review = _canonical_quotes({"condition_checks": [check]}, facts)
    assert review["condition_checks"][0]["fact_ids"] == []
    assert review["condition_checks"][0]["evidence_ids"] == []


def test_ancestor_review_uses_sources_linked_to_the_ancestor_not_leaf_conditions():
    from rag.llm.review.prerequisites import parent_review

    def node(code, label):
        return {"code": code, "level": len(code), "evidence_labels": [label]}

    def candidate(code, chain, labels, notes, contexts):
        return {
            "code": code,
            "wording_label": labels[0],
            "hierarchy": {"status": "VERIFIED", "chain": chain},
            "required_citation_labels": labels,
            "related_note_labels": notes,
            "context_labels": contexts,
        }

    heading_a, heading_b = node("1001", "S1"), node("1002", "S2")
    parent = candidate("1001", [heading_a], ["S1", "S3"], ["S3"], [])
    a = candidate("100110", [heading_a, node("100110", "S4")],
                  ["S1", "S4", "S6"], ["S5"], ["S6"])
    b = candidate("100210", [heading_b, node("100210", "S7")],
                  ["S2", "S7"], [], [])
    row = {
        "result_id": "R1", "objective_id": "G1", "item_id": "I1",
        "kind": "CLASSIFY", "status": "RECOMMENDATION", "valid": True,
        "level": 6, "suggested_hs_code": a["code"],
    }
    context = {
        "candidate_evidence": [a, b],
        "ancestor_evidence": {parent["code"]: parent},
        "sources": [{"label": f"S{i}"} for i in range(1, 8)],
        "request": {"objectives": [{"id": "G1", "level": 6}]},
    }
    job, scope = parent_review(row, context)
    assert job["level"] == 4
    actual = next(c for c in scope["candidate_evidence"] if c["code"] == parent["code"])
    assert actual["required_citation_labels"] == ["S1", "S3"]
    assert actual["related_note_labels"] == ["S3"]
    assert actual["note_scope_required"]


@pytest.mark.parametrize(
    "query,expected_facts",
    [
        (
            "Phân loại mã HS cho đồng hồ đeo tay chạy pin điện tử chỉ có mặt hiển thị cơ học, vỏ bằng thép không gỉ",
            [
                "đồng hồ đeo tay chạy pin điện tử chỉ có mặt hiển thị cơ học",
                "vỏ bằng thép không gỉ",
            ],
        ),
        (
            "Tra cứu mã HS của máy biến áp khô 50 kVA",
            ["máy biến áp khô 50 kVA"],
        ),
        (
            "Xác định mã số HS 8 số đối với sản phẩm xe đạp khung nhôm",
            ["xe đạp khung nhôm"],
        ),
        (
            "HS code for stainless steel quartz wristwatch",
            ["stainless steel quartz wristwatch"],
        ),
    ],
)
def test_classification_leadin_preserves_product_facts(query, expected_facts):
    from rag.llm.evidence.evidence import bind_user_context
    from rag.llm.evidence.proof_contract import product_fact_ids

    uc = bind_user_context(query)
    allowed_ids = set(product_fact_ids(uc))
    allowed_texts = {s["text"] for s in uc["statements"] if s["id"] in allowed_ids}
    for fact in expected_facts:
        assert fact in allowed_texts, f"Expected {fact!r} in allowed_texts={allowed_texts}"


@pytest.mark.parametrize(
    "query",
    [
        "Hãy xác định mã HS và căn cứ pháp lý.",
        "Hãy tìm quy định về máy này",
        "Thiết bị này có đáp ứng điều kiện không?",
    ],
)
def test_classification_leadin_keeps_non_product_questions_filtered(query):
    from rag.llm.evidence.evidence import bind_user_context
    from rag.llm.evidence.proof_contract import product_fact_ids

    assert product_fact_ids(bind_user_context(query)) == []
