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
