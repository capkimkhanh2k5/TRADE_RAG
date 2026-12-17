"""Snapshot-bound evidence IDs; the backend alone renders labels and exact quotes."""

import re

from rag.llm.review.disambiguation import disambiguation_errors, review_scope
from rag.llm.validation.answer import _folded, _folded_index, _normalized, match_user_quote, schema_errors
from rag.llm.validation.quantitative import _proves, _quantities
from rag.prompts.schemas.answer import (
    MODEL_ANSWER_SCHEMA,
    MODEL_DECISION_REVIEW_SCHEMA,
    MODEL_DISAMBIGUATION_REVIEW_SCHEMA,
    MODEL_PRODUCT_REVIEW_SCHEMA,
)
from rag.utils.files import digest


def bind_evidence(sources: list[dict], snapshot=None) -> list[dict]:
    return [
        {
            **source,
            "evidence_id": "E"
            + digest([snapshot, source["id"], source["text"], 0, len(source["text"])])[:20],
        }
        for source in sources
    ]


def source_registry(context: dict) -> dict[str, dict]:
    return {s["evidence_id"]: s for s in context["sources"]}


def model_sources(sources: list[dict]) -> list[dict]:
    return [
        {key: value for key, value in source.items() if key not in {"label", "id"}}
        for source in sources
    ]


def model_candidate(candidate: dict, sources: list[dict]) -> dict:
    labels = {source["label"]: source["evidence_id"] for source in sources}

    def project(value):
        if isinstance(value, list):
            return [project(item) for item in value]
        if not isinstance(value, dict):
            return value
        projected = {}
        for key, item in value.items():
            if key.endswith("_labels"):
                projected[key.removesuffix("_labels") + "_evidence_ids"] = [
                    labels[v] for v in item if v in labels
                ]
            elif key.endswith("_label"):
                projected[key.removesuffix("_label") + "_evidence_id"] = labels.get(item, "")
            else:
                projected[key] = project(item)
        return projected

    return project(candidate)


_CLASSIFICATION_LEADIN_RE = re.compile(
    r"^\s*(?:"
    r"(?:(?:hay|can|nho|xin|vui long|toi muon|chung toi muon|can duoc)\s+){0,3}"
    r"(?:(?:phan loai|xac dinh|tra cuu|tim|tu van|ap|de xuat|kiem tra|ho tro(?:\s+(?:phan loai|ap))?)\s+)?"
    r"(?:(?:hang hoa|san pham)\s+(?:theo\s+)?)?"
    r"(?:ma(?:\s+so)?\s*(?:hs|ahtn|hang(?: hoa)?|bieu thue)|hs(?:\s+code)?|ahtn)"
    r"(?:\s+\d+\s*(?:chu\s+)?so)?"
    r"(?:\s*(?:chinh xac|la gi|la bao nhieu))?"
    r"\s*(?:(?:cho|cua|doi voi|voi)\s+|:\s*)"
    r"(?:(?:san pham|mat hang|hang hoa|lo hang)\s+)?"
    r"|"
    r"(?:(?:please|can you|could you|help(?:\s+me)?)\s+)?"
    r"(?:(?:classify|determine|find|check|lookup|look up|what is(?:\s+the)?)\s+)?"
    r"(?:the\s+)?(?:hs|ahtn|tariff)(?:\s+code)?(?:\s*\(\d+\s*digits?\))?"
    r"\s*(?:for|of)\s+"
    r"(?:(?:the\s+)?(?:product|item|goods)\s+)?"
    r")"
)


def bind_user_context(question: str) -> dict:
    """Preserve human turns and literal clauses; assign IDs without classifying products."""
    turns = re.split(r"\n\nThông tin người dùng bổ sung ở lượt \d+: ", question)
    statements = []
    for index, text in enumerate(turns, 1):
        spans = {(0, len(text))}
        if len(text) <= 4000:
            for pattern in (
                r"(?:\.(?=\s|$)|[;\n!?])+",
                r"(?:\.(?=\s|$)|(?<!\d),|,(?!\d)|[;\n!?])+",
            ):
                pos = 0
                for match in re.finditer(pattern, text):
                    chunk = text[pos : match.start()]
                    start = pos + len(chunk) - len(chunk.lstrip())
                    end = pos + len(chunk.rstrip())
                    if start < end:
                        spans.add((start, end))
                    pos = match.end()
                tail = text[pos:]
                start = pos + len(tail) - len(tail.lstrip())
                end = pos + len(tail.rstrip())
                if start < end:
                    spans.add((start, end))

            # Strip classification request lead-ins ("Phân loại mã HS cho ...", "HS code for ...")
            # so product facts remain selectable without legal-request noise.
            derived_spans: set[tuple[int, int]] = set()
            for start, end in list(spans):
                segment = text[start:end]
                folded, origin = _folded_index(segment)
                lead = _CLASSIFICATION_LEADIN_RE.match(folded)
                if lead and lead.end() < len(origin):
                    sub_start = start + origin[lead.end()]
                    while sub_start < end and text[sub_start].isspace():
                        sub_start += 1
                    sub_end = end
                    while sub_end > sub_start and text[sub_end - 1].isspace():
                        sub_end -= 1
                    if sub_start < sub_end:
                        derived_spans.add((sub_start, sub_end))
            spans.update(derived_spans)

        seen: set[str] = set()
        for start, end in sorted(spans):
            quote = text[start:end]
            if quote.strip() and quote not in seen:
                seen.add(quote)
                statements.append(
                    {
                        "id": "U" + digest([index, text, start, end])[:20],
                        "turn": index,
                        "text": quote,
                        "start": start,
                        "end": end,
                    }
                )
    return {"statements": statements, "interpretation": "USER_STATEMENTS_NOT_VERIFIED_FACTS"}


def user_registry(context: dict) -> dict[str, dict]:
    return {row["id"]: row for row in context["user_context"]["statements"]}


def render_claims(claims: list[dict], context: dict) -> tuple[str, list[dict], list[str]]:
    sources, statements = source_registry(context), user_registry(context)
    parts: list[str] = []
    errors: list[str] = []
    cited: dict[str, dict] = {}
    for claim in claims:
        text = claim["text"].strip()
        if re.search(r"\[S\d+(?:\]|:)", text):
            errors.append("Model chỉ trả evidence_ids; nhãn [S#] do backend dựng.")
        if re.search(r"\b(?:E|U)[0-9a-f]{16,}\b", text):
            errors.append(
                "Không viết registry ID trong text; backend dựng citation từ evidence_ids."
            )
        selected = []
        for eid in dict.fromkeys(claim["evidence_ids"]):
            if eid not in sources:
                errors.append("ID chứng cứ không tồn tại hoặc thuộc snapshot khác: " + eid)
            else:
                source = sources[eid]
                selected.append(source["label"])
                cited.setdefault(
                    source["label"], {"label": source["label"], "quote": source["text"]}
                )
        if claim["kind"] == "PRODUCT_FACT" and not claim["fact_ids"]:
            errors.append("Nhận định hàng hóa phải tham chiếu lời người dùng qua fact_ids.")
        if any(sid not in statements for sid in claim["fact_ids"]):
            errors.append("ID lời người dùng không tồn tại hoặc không thuộc ngữ cảnh hiện tại.")
        parts.append(
            text + (" " + " ".join(f"[{label}]" for label in selected) if selected else "")
        )
    return " ".join(parts), list(cited.values()), list(dict.fromkeys(errors))


def pending_text(status: str, claims: list[dict]) -> str:
    if claims:
        return ""
    return {
        "MISSING_PRODUCT_INFO": "Cần bổ sung dữ kiện để hoàn tất mục tiêu.",
        "INSUFFICIENT_LEGAL_EVIDENCE": "Nguồn hiện có chưa đủ để hoàn tất mục tiêu.",
    }.get(status, "")


def unique_clarifications(items: list[dict]) -> list[dict]:
    """One question per declared attribute and source set, within the same item."""
    seen = set()
    result = []
    for item in items:
        key = (
            _folded(item["attribute"]).strip(),
            tuple(sorted(item.get("source_ids", item.get("evidence_ids", [])))),
        )
        if key not in seen:
            result.append(item)
            seen.add(key)
    return result



_FOLLOWUP_BOILERPLATE_PHRASES = (
    "vui long",
    "cho biet",
    "xac nhan",
    "du kien",
    "nhap khau",
    "xuat khau",
    "trang thai",
    "san pham",
    "mat hang",
    "hang hoa",
    "bao nhieu",
    "nhu the nao",
    "hay khong",
    "co phai",
    "loai khac",
    "hoan chinh",
    "bo sung",
    "cung cap",
    "thong tin",
    "du lieu",
    "thong so",
    "theo thiet ke",
    "theo tai lieu",
    "please confirm",
    "expected to be",
    "intended for",
)
_BOILERPLATE_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(p) for p in sorted(_FOLLOWUP_BOILERPLATE_PHRASES, key=len, reverse=True)) + r")\b"
)
_FOLLOWUP_STOPWORDS = frozenset(
    {
        "la", "gi", "co", "khong", "hay", "hoac", "duoc", "cua", "va", "o",
        "dang", "nay", "loai", "khac", "trong", "tu", "den", "voi", "de",
        "khi", "da", "chua", "se", "can", "bo", "theo", "cac", "mot",
        "nhung", "cho", "ve", "tren", "duoi", "tai", "bang", "the", "nao",
        "nhu", "hang",
        "is", "are", "was", "were", "be", "or", "and", "of", "a", "an",
        "to", "for", "in", "on", "by", "with", "as", "at", "from",
        "what", "which", "whether", "does", "do", "this", "that",
        "imported", "exported", "product", "item", "goods",
    }
)
_PREDICATE_MARKER_RE = re.compile(
    r"\b(?:du kien|co phai|dung de|su dung|hoat dong|thuoc|duoc|nhap khau|xuat khau|"
    r"co|la|is|are|was|were|has|have|uses|imported|exported)\b"
)
_ENTITY_OWNER_RE = re.compile(r"\b(?:cua|of)\b")
_UNIT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "power",
        re.compile(r"\b(?:kw|mw|hp|watt|watts|cong suat|ma luc)\b|\(\s*w\s*\)|\b\d+(?:[.,]\d+)?\s*w\b"),
    ),
    (
        "voltage",
        re.compile(r"\b(?:kv|volt|volts|dien ap|hieu dien the)\b|\(\s*[mk]?v\s*\)|\b\d+(?:[.,]\d+)?\s*[mk]?v\b|\bbao nhieu\s+v\b"),
    ),
    (
        "current",
        re.compile(r"\b(?:amp|amps|ampe|cuong do dong dien|dong dien)\b|\(\s*[mk]?a\s*\)|\b\d+(?:[.,]\d+)?\s*[mk]?a\b|\bbao nhieu\s+a\b"),
    ),
    ("displacement", re.compile(r"\b(?:cc|cm3|xi lanh|dung tich)\b")),
    (
        "mass",
        re.compile(r"\b(?:kg|kilogram|gram|trong luong|khoi luong|gvw)\b|\(\s*(?:tan|kg|g)\s*\)|\b\d+(?:[.,]\d+)?\s*(?:tan|kg|g)\b|\bbao nhieu\s+(?:tan|kg)\b"),
    ),
    (
        "length",
        re.compile(r"\b(?:mm|cm|km|chieu dai|chieu rong|chieu cao|chieu day|duong kinh|do day)\b|\(\s*m\s*\)|\b\d+(?:[.,]\d+)?\s*m\b"),
    ),
    (
        "energy",
        re.compile(r"\b(?:kwh|wh|mah|dung luong pin)\b|\(\s*ah\s*\)|\b\d+(?:[.,]\d+)?\s*ah\b"),
    ),
    ("temperature", re.compile(r"\b(?:nhiet do|do c|celsius|kelvin)\b|°\s*c\b")),
    ("frequency", re.compile(r"\b(?:hz|khz|mhz|ghz|tan so)\b")),
    ("speed", re.compile(r"\b(?:rpm|vong/phut|km/h|toc do)\b")),
    ("percentage", re.compile(r"%|\b(?:phan tram|ham luong|ty le)\b")),
)


def _discriminating_tokens(text: str, excluded: set[str] | frozenset[str] = frozenset()) -> set[str]:
    folded = _folded(_normalized(text))
    cleaned = _BOILERPLATE_RE.sub(" ", folded)
    tokens = re.findall(r"[a-z0-9]+", cleaned)
    return {
        tok
        for tok in tokens
        if tok not in _FOLLOWUP_STOPWORDS
        and tok not in excluded
        and (len(tok) > 1 or tok.isdigit())
    }


def _unit_dimensions(text: str) -> set[str]:
    folded = _folded(_normalized(text))
    return {dim for dim, pattern in _UNIT_PATTERNS if pattern.search(folded)}


def _subject_entity_tokens(question: str, excluded: set[str] | frozenset[str]) -> set[str]:
    folded = _folded(_normalized(question))
    match = _PREDICATE_MARKER_RE.search(folded)
    if not match:
        return set()
    subject = folded[: match.start()].strip()
    if not subject:
        return set()
    owner_parts = _ENTITY_OWNER_RE.split(subject)
    entity_phrase = owner_parts[-1] if len(owner_parts) > 1 else subject
    return _discriminating_tokens(entity_phrase, excluded)


def _overlap_coeff(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def _dice_coeff(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return (2 * len(a & b)) / (len(a) + len(b))


def _semantically_equivalent_followup(
    item: dict, existing: dict, anchor_tokens: set[str]
) -> bool:
    item_q, existing_q = item.get("question", ""), existing.get("question", "")
    dims_a, dims_b = _unit_dimensions(item_q), _unit_dimensions(existing_q)
    if dims_a and dims_b and dims_a.isdisjoint(dims_b):
        return False

    attr_a = _discriminating_tokens(item.get("attribute", ""), anchor_tokens)
    attr_b = _discriminating_tokens(existing.get("attribute", ""), anchor_tokens)
    if _overlap_coeff(attr_a, attr_b) >= 0.75:
        return True

    tok_a = _discriminating_tokens(item_q, anchor_tokens)
    tok_b = _discriminating_tokens(existing_q, anchor_tokens)
    if not tok_a or not tok_b:
        return False

    # Remove shared product/subject entity tokens so unrelated attributes of the same
    # long product phrase do not inflate similarity even when item_anchor is omitted.
    subj_a = _subject_entity_tokens(item_q, anchor_tokens)
    subj_b = _subject_entity_tokens(existing_q, anchor_tokens)
    shared_entity = subj_a & subj_b
    if (
        len(shared_entity) >= 2
        and _overlap_coeff(subj_a, subj_b) >= 0.70
        and len(tok_a - shared_entity) >= 2
        and len(tok_b - shared_entity) >= 2
    ):
        tok_a = tok_a - shared_entity
        tok_b = tok_b - shared_entity

    shared = tok_a & tok_b
    if len(shared) < 2:
        return False
    overlap = _overlap_coeff(tok_a, tok_b)
    if overlap >= 0.65 and _dice_coeff(tok_a, tok_b) >= 0.55:
        return True
    shared_sources = set(item.get("source_ids", [])) & set(existing.get("source_ids", []))
    return bool(shared_sources) and overlap >= 0.50


def merge_followups(items: list[dict], *, item_anchor: str = "") -> list[dict]:
    """Merge questions for one product by attribute, predicate identity, or semantic equivalence."""
    anchor_head = re.split(r"[,;.(]", item_anchor or "", maxsplit=1)[0]
    anchor_tokens = _discriminating_tokens(anchor_head) if anchor_head.strip() else set()
    result: list[dict] = []
    for item in items:
        question = item["question"].strip()
        if not question:
            continue
        attribute = _folded(_normalized(item.get("attribute", "")))
        condition_ids = set(item.get("condition_ids", []))
        for existing in result:
            if (
                attribute and attribute == _folded(_normalized(existing.get("attribute", "")))
                or condition_ids.intersection(existing.get("condition_ids", []))
                or _folded(_normalized(question)).rstrip("?.")
                == _folded(_normalized(existing["question"])).rstrip("?.")
                or _semantically_equivalent_followup(item, existing, anchor_tokens)
            ):
                for key in ("condition_ids", "source_ids", "evidence_ids"):
                    refs = [*existing.get(key, []), *item.get(key, [])]
                    if refs:
                        existing[key] = list(dict.fromkeys(refs))
                break
        else:
            result.append({**item, "question": question})
    return result


def clarification_errors(items: list[dict], context: dict) -> list[str]:
    from rag.llm.evidence.conditions import condition_ref_errors, predicate_errors

    sources, errors = source_registry(context), []
    statements = user_registry(context).values()
    for item in items:
        errors.extend(predicate_errors(item, context))
        if (context.get("review_conditions") or item.get("condition_ids")) and item[
            "attribute"
        ] not in {
            "product_type",
            "question_scope",
        }:
            errors.extend(condition_ref_errors(item, context))
        if not item.get("evidence_ids") and item.get("attribute") not in {"product_type", "question_scope"}:
            matched = [
                s["evidence_id"]
                for s in sources.values()
                if _folded(item.get("attribute", "")) in _folded(s.get("text", ""))
                or any(
                    p in _folded(s.get("text", ""))
                    for p in re.split(r"[,;?]", _folded(item.get("question", "")))
                    if len(p.strip()) > 6
                )
            ]
            if matched:
                item["evidence_ids"] = [matched[0]]
        refs = item["evidence_ids"]
        if any(eid not in sources for eid in refs):
            errors.append("Câu hỏi tham chiếu ID nguồn không tồn tại hoặc đã thay đổi.")
            continue
        if item["attribute"] not in {"product_type", "question_scope"} and not refs:
            errors.append("Câu hỏi thuộc tính phải tham chiếu điều kiện quyết định từ nguồn.")
        if "criterion_quote" in item:
            quote = item["criterion_quote"]
            if refs and (
                not quote.strip() or not any(quote in sources[eid]["text"] for eid in refs)
            ):
                errors.append(
                    "[CRITERION_QUOTE_INVALID] Mệnh đề làm căn cứ hỏi chưa nằm nguyên văn trong nguồn tham chiếu."
                )
            if not refs and quote:
                errors.append("[CRITERION_QUOTE_INVALID] Mệnh đề nguồn chưa có ID tham chiếu.")
        attribute = _folded(item["attribute"]).strip()
        if context.get("proof_required") and refs:
            from rag.llm.validation.proof import proof_errors

            errors.extend(
                proof_errors(
                    {"assessment": "MISSING_PRODUCT_INFO", "proof": item.get("proof")},
                    context,
                    target=item["question"],
                    evidence_ids=refs,
                )
            )
        thresholds = [
            q
            for eid in refs
            if attribute in _folded(sources[eid]["text"])
            for q in _quantities(sources[eid]["text"])
        ]
        measurements = [
            q
            for statement in statements
            if attribute in _folded(statement["text"])
            for q in _quantities(statement["text"], facts=True)
        ]
        if thresholds and all(
            (matching := [q for q in measurements if q.dimension == threshold.dimension])
            and all(_proves(q, threshold) for q in matching)
            for threshold in thresholds
        ):
            errors.append(
                "Không hỏi lại số đo/giới hạn đã được người dùng cung cấp đủ để đối chiếu "
                "điều kiện nguồn. Lỗi trích đoạn không có nghĩa là thiếu dữ kiện."
            )
    return list(dict.fromkeys(errors))


def decode_answer(value: dict, context: dict) -> tuple[dict, list[str]]:
    errors = schema_errors(value, MODEL_ANSWER_SCHEMA)
    if errors:
        return {}, errors
    text, citations, errors = render_claims(value["claims"], context)
    if context.get("proof_required"):
        from rag.llm.validation.proof import proof_errors

        for claim in value["claims"]:
            errors.extend(
                proof_errors(
                    {
                        **claim,
                        "assessment": "FACT_SUPPORTED"
                        if claim["kind"] == "PRODUCT_FACT"
                        else "APPLICATION"
                        if claim["fact_ids"]
                        else "REFERENCE",
                    },
                    context,
                    target=claim["text"],
                    product=bool(claim["fact_ids"]),
                    evidence_ids=claim["evidence_ids"],
                    fact_ids=claim["fact_ids"],
                )
            )
    text = text or pending_text(value["status"], value["claims"])
    if not value["claims"] and not text:
        errors.append(
            "[CLAIMS_REQUIRED] Trạng thái hoàn thành/thẩm định cần nhận định để kiểm tra."
        )
    errors.extend(clarification_errors(value["clarifications"], context))
    if value["status"] != "MISSING_PRODUCT_INFO" and value["clarifications"]:
        errors.append("Chỉ MISSING_PRODUCT_INFO được hỏi làm rõ.")
    return {
        "status": value["status"],
        "answer": text,
        "suggested_hs_code": value["suggested_hs_code"],
        "alternatives": [],
        "citations": citations,
        "missing_information": [
            item["question"] for item in unique_clarifications(value["clarifications"])
        ],
        "missing_legal_evidence": value["missing_legal_evidence"],
    }, errors


def decode_product_review(
    value: dict, context: dict, *, candidate_code: str | None = None
) -> tuple[dict, list[str]]:
    comparison = bool(review_scope(context, candidate_code))
    schema = MODEL_DISAMBIGUATION_REVIEW_SCHEMA if comparison else MODEL_PRODUCT_REVIEW_SCHEMA
    errors = schema_errors(value, schema)
    if errors:
        return {}, errors
    if candidate_code:
        from rag.llm.evidence.proof_contract import proof_roles

        value = proof_roles(value, context, candidate_code)
    errors = clarification_errors(value["clarifications"], context)
    if value["status"] != "MISSING_PRODUCT_INFO" and value["clarifications"]:
        errors.append("Chỉ MISSING_PRODUCT_INFO được yêu cầu người dùng bổ sung dữ kiện")
    if comparison:
        errors.extend(disambiguation_errors(value, context, candidate_code))
    sources, statements = source_registry(context), user_registry(context)
    if context.get("proof_required"):
        from rag.llm.validation.proof import proof_errors

        if value["status"] == "SUPPORTED":
            errors.extend(
                proof_errors(
                    {
                        "proof": value.get("reason_proof"),
                        "assessment": {
                            "SUPPORTED": "APPLICATION",
                            "REJECTED": "CONTRADICTED",
                            "REQUIRES_REVIEW": "UNRESOLVED_APPLICATION",
                        }.get(value["status"], value["status"]),
                    },
                    context,
                    target=value["reason"],
                    product=value["status"] == "SUPPORTED",
                )
            )
        for check in value["condition_checks"]:
            target = check.get("criterion_quote") or sources.get(check["evidence_id"], {}).get(
                "text"
            )
            errors.extend(
                proof_errors(
                    check,
                    context,
                    target=target,
                    product=check["assessment"] in {"SATISFIED", "CONTRADICTED"},
                    evidence_ids=[check["evidence_id"]],
                    fact_ids=check["fact_ids"],
                )
            )
    facts, checks = [], []
    for check in value["condition_checks"]:
        from rag.llm.evidence.conditions import predicate_errors

        errors.extend(predicate_errors(check, context))
        source = sources.get(check["evidence_id"])
        refs = check["fact_ids"]
        if not source:
            errors.append("Điều kiện tham chiếu ID nguồn không tồn tại hoặc đã thay đổi.")
            continue
        if any(sid not in statements for sid in refs):
            errors.append("Điều kiện tham chiếu ID lời người dùng không tồn tại.")
            continue
        if context.get("reasoning_contract") == "semantic-v1" and check["assessment"] in {
            "SATISFIED",
            "CONTRADICTED",
        }:
            from rag.llm.contracts.obligations import fact_errors, temporal_errors

            errors.extend(fact_errors(refs, context))
            errors.extend(temporal_errors([check["evidence_id"]], context))
        indices = []
        for quote in check["user_quotes"]:
            matched = match_user_quote(quote, [statements[sid]["text"] for sid in refs])
            if not matched:
                errors.append("Trích đoạn kiểm tra không thuộc lời người dùng được tham chiếu.")
                continue
            fact = {"fact": matched, "user_quote": matched}
            if fact not in facts:
                facts.append(fact)
            indices.append(facts.index(fact))
        checks.append(
            {
                "source_label": source["label"],
                "source_quote": source["text"],
                "assessment": check["assessment"],
                "product_fact_indices": indices,
                **(
                    {"proof_role": check["proof_role"], "target_codes": check["target_codes"]}
                    if "proof_role" in check
                    else {}
                ),
            }
        )
    return {
        "status": value["status"],
        "reason": value["reason"],
        "product_facts": facts,
        "condition_checks": checks,
        "missing_information": [
            item["question"] for item in unique_clarifications(value["clarifications"])
        ],
        "missing_legal_evidence": value["missing_legal_evidence"],
    }, errors


def decode_decision_review(value: dict, context: dict) -> tuple[dict, list[str]]:
    errors = schema_errors(value, MODEL_DECISION_REVIEW_SCHEMA)
    if errors:
        return {}, errors
    sources, statements = source_registry(context), user_registry(context)
    errors = clarification_errors(value["clarifications"], context)
    identity_refs = value["identity_fact_ids"]
    if any(sid not in statements for sid in identity_refs):
        errors.append("Nhận diện phải tham chiếu lời người dùng trong ngữ cảnh hiện tại.")
    if value["identity_status"] == "IDENTIFIED":
        if not identity_refs or not value["product_type"].strip():
            errors.append("Nhận diện phải có tên loại hàng và ID lời người dùng làm căn cứ.")
    elif identity_refs or value["product_type"]:
        errors.append("Chưa nhận diện hoặc không áp dụng phải để trống loại hàng và ID nhận diện.")
    text, citations, claim_errors = render_claims(value["retained_qa"], context)
    errors.extend(claim_errors)
    if context.get("proof_required"):
        from rag.llm.validation.proof import proof_errors

        for claim in value["retained_qa"]:
            errors.extend(
                proof_errors(
                    {
                        **claim,
                        "assessment": "APPLICATION" if claim.get("fact_ids") else "REFERENCE",
                    },
                    context,
                    target=claim["text"],
                    product=bool(claim.get("fact_ids")),
                    evidence_ids=claim["evidence_ids"],
                    fact_ids=claim["fact_ids"],
                )
            )
    clarifications = []
    for item in value["clarifications"]:
        selected = [sources[eid] for eid in item["evidence_ids"] if eid in sources]
        basis = {
            "product_type": "SOURCE_CONDITION" if selected else "PRODUCT_IDENTITY",
            "question_scope": "QUESTION_SCOPE",
        }.get(item["attribute"], "SOURCE_CONDITION")
        source = selected[0] if selected else {}
        clarifications.append(
            {
                "question": item["question"],
                "basis": basis,
                "source_label": source.get("label", ""),
                "source_quote": source.get("text", ""),
            }
        )
    return {
        **{key: value[key] for key in ("request_kind", "identity_status", "decision", "reason")},
        "product_type": value["product_type"],
        "product_type_quote": statements[identity_refs[0]]["text"]
        if identity_refs and identity_refs[0] in statements
        else "",
        "retained_qa": {"answer": text, "citations": citations},
        "clarifications": clarifications,
    }, errors
