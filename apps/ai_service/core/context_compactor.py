"""Context compaction, free-text truncation, and untrusted-data delimiter wrapping."""

from __future__ import annotations

import copy
import json
import re
from typing import Any, Dict, List

_DELIMITER_TAG_RE = re.compile(r"</?(?:erp_facts|document_text|deep_rag_result)\b[^>]*>", re.IGNORECASE)
_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

_FREE_TEXT_KEYS = {
    "description",
    "notes",
    "remarks",
    "discrepancy_details",
    "resolution_reason",
    "resolution_result",
    "resolution_notes",
    "title",
    "reason",
    "summary",
    "item_name",
}


def sanitize_untrusted_text(text: Any, max_chars: int = 400) -> str:
    """Strip control characters, neutralize delimiter tags, and cap length."""
    if text is None:
        return ""
    cleaned = _CONTROL_CHAR_RE.sub(" ", str(text))
    cleaned = _DELIMITER_TAG_RE.sub("[tag-removed]", cleaned).strip()
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max(0, max_chars - 1)].rstrip() + "…"


def _truncate_tree(value: Any, *, max_chars: int = 400, depth: int = 0) -> Any:
    if depth > 6:
        return "[truncated]"
    if isinstance(value, str):
        return sanitize_untrusted_text(value, max_chars=max_chars)
    if isinstance(value, list):
        return [_truncate_tree(item, max_chars=max_chars, depth=depth + 1) for item in value[:40]]
    if isinstance(value, dict):
        out: Dict[str, Any] = {}
        for k, v in value.items():
            limit = max_chars if str(k) in _FREE_TEXT_KEYS else 800
            out[k] = _truncate_tree(v, max_chars=limit, depth=depth + 1)
        return out
    return value


def _compact_costing(costing: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(costing)
    items = list(out.get("cost_items") or [])
    if len(items) > 30:
        items.sort(
            key=lambda r: (
                0 if str((r or {}).get("status") or "") not in ("Verified", "Allocated") else 1,
                -abs(float((r or {}).get("actual_cost") or 0) - float((r or {}).get("estimated_cost") or 0)),
            )
        )
        out["cost_items"] = items[:30]
        out["cost_items_truncated"] = len(items) - 30
    alloc_items = list(out.get("items_to_allocate") or [])
    if len(alloc_items) > 30:
        out["items_to_allocate"] = alloc_items[:30]
        out["items_to_allocate_truncated"] = len(alloc_items) - 30
    return out


def _compact_exceptions(exc_block: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(exc_block)
    items = list(out.get("items") or [])
    if len(items) > 15:
        out["items"] = items[:15]
        out["items_truncated"] = len(items) - 15
    return out


def _compact_actions(actions: List[Any]) -> List[Any]:
    if len(actions) <= 15:
        return actions
    prioritized = sorted(
        actions,
        key=lambda a: (1 if isinstance(a, dict) and a.get("status") == "Completed" else 0),
    )
    return prioritized[:15]


def compact_erp_facts(facts: Dict[str, Any], task: str = "") -> Dict[str, Any]:
    """Compact erp_facts arrays and truncate untrusted free-text before sending to LLM."""
    compacted = copy.deepcopy(facts or {})
    if task == "cost" and isinstance(compacted.get("warehouse"), dict):
        compacted["warehouse"].pop("attached_evidence_files", None)
    if isinstance(compacted.get("warehouse"), dict):
        wh = compacted["warehouse"]
        if "container_seal_intact" in wh:
            wh["seal_status"] = "Còn nguyên seal" if wh.pop("container_seal_intact") else "Seal bất thường / đã mở"
        files = wh.get("attached_evidence_files")
        if isinstance(files, list) and len(files) > 10:
            wh["attached_evidence_files"] = files[:10]
    if isinstance(compacted.get("costing"), dict):
        compacted["costing"] = _compact_costing(compacted["costing"])
    if isinstance(compacted.get("exceptions"), dict):
        compacted["exceptions"] = _compact_exceptions(compacted["exceptions"])
    if isinstance(compacted.get("actions"), list):
        compacted["actions"] = _compact_actions(compacted["actions"])
    if isinstance(compacted.get("action_items"), list):
        compacted["action_items"] = _compact_actions(compacted["action_items"])
    return _truncate_tree(compacted, max_chars=400)


def wrap_erp_facts(facts: Dict[str, Any], *, tag: str = "erp_facts") -> str:
    """Serialize facts inside explicit XML-style untrusted data delimiters."""
    payload = json.dumps(facts, ensure_ascii=False, default=str)
    payload = _DELIMITER_TAG_RE.sub("[tag-removed]", payload)
    return f"<{tag}>\n{payload}\n</{tag}>"
