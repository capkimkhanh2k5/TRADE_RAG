"""Safe Markdown-to-HTML renderer supporting headings (h3/h4), lists (ul/ol), tables, and XSS escaping."""

from __future__ import annotations

import html
import re
from typing import List, Optional, Tuple

_TECH_LEAKAGE_PATTERNS: Tuple[Tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\(\s*`?docstatus`?\s*[:=]\s*2\s*\)", re.IGNORECASE), "(đã hủy)"),
    (re.compile(r"`?docstatus`?\s*[:=]\s*2\b", re.IGNORECASE), "trạng thái đã hủy"),
    (re.compile(r"\(\s*`?docstatus`?\s*[:=]\s*1\s*\)", re.IGNORECASE), "(đã duyệt)"),
    (re.compile(r"`?docstatus`?\s*[:=]\s*1\b", re.IGNORECASE), "trạng thái đã duyệt"),
    (re.compile(r"\(\s*`?docstatus`?\s*[:=]\s*0\s*\)", re.IGNORECASE), "(bản nháp)"),
    (re.compile(r"`?docstatus`?\s*[:=]\s*0\b", re.IGNORECASE), "trạng thái bản nháp"),
    (re.compile(r"\(\s*`?container_seal_intact`?\s*[:=]\s*true\s*\)", re.IGNORECASE), ""),
    (re.compile(r"`?container_seal_intact`?\s*[:=]\s*true\b", re.IGNORECASE), "container còn nguyên seal"),
    (re.compile(r"\(\s*`?container_seal_intact`?\s*[:=]\s*false\s*\)", re.IGNORECASE), "(seal bất thường)"),
    (re.compile(r"`?container_seal_intact`?\s*[:=]\s*false\b", re.IGNORECASE), "seal container bất thường"),
    (re.compile(r"\(\s*`?space_reserved`?\s*[:=]\s*false\s*\)", re.IGNORECASE), ""),
    (re.compile(r"`?space_reserved`?\s*[:=]\s*false\b", re.IGNORECASE), "chưa đặt chỗ mặt bằng"),
    (re.compile(r"\(\s*`?space_reserved`?\s*[:=]\s*true\s*\)", re.IGNORECASE), ""),
    (re.compile(r"`?space_reserved`?\s*[:=]\s*true\b", re.IGNORECASE), "đã đặt chỗ mặt bằng"),
    (re.compile(r"\(\s*`?last_synced_at`?\s*\)", re.IGNORECASE), ""),
    (re.compile(r"`?last_synced_at`?\b", re.IGNORECASE), "thời điểm đồng bộ gần nhất"),
    (re.compile(r"`?available_allocation_rules`?\b", re.IGNORECASE), "danh sách quy tắc phân bổ hợp lệ"),
    (re.compile(r"\(\s*`?stock_receipt_effective`?\s*[:=]\s*false\s*\)", re.IGNORECASE), "(chưa có hiệu lực nhập kho)"),
    (re.compile(r"`?stock_receipt_effective`?\s*[:=]\s*false\b", re.IGNORECASE), "chưa có hiệu lực nhập kho"),
    (re.compile(r"`?stock_receipt_effective`?\s*[:=]\s*true\b", re.IGNORECASE), "đã có hiệu lực nhập kho"),
    (re.compile(r"`?lcv_capitalized`?\s*[:=]\s*false\b", re.IGNORECASE), "chưa vốn hóa LCV"),
    (re.compile(r"`?lcv_capitalized`?\s*[:=]\s*true\b", re.IGNORECASE), "đã vốn hóa LCV"),
    (re.compile(r"`?discrepancy_resolved`?\s*[:=]\s*false\b", re.IGNORECASE), "chưa chốt xử lý chênh lệch"),
    (re.compile(r"`?discrepancy_resolved`?\s*[:=]\s*true\b", re.IGNORECASE), "đã chốt xử lý chênh lệch"),
)


def strip_technical_leakage(text: str) -> str:
    """Replace stray internal ERP/JSON boolean tokens if a lighter fallback model echoes them."""
    cleaned = text or ""
    for pat, repl in _TECH_LEAKAGE_PATTERNS:
        cleaned = pat.sub(repl, cleaned)
    cleaned = re.sub(r"\(\s*\)", "", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"[ \t]+([.,;:])", r"\1", cleaned)
    return cleaned.strip()


def _inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    return escaped


def _is_table_row(line: str) -> bool:
    s = line.strip()
    return s.startswith("|") and s.endswith("|") and len(s) >= 3


def _is_table_separator(line: str) -> bool:
    s = line.strip().strip("|").strip()
    if not s:
        return False
    cells = [c.strip() for c in s.split("|")]
    return all(bool(re.match(r"^:?-{2,}:?$", c)) for c in cells)


def _split_table_cells(line: str) -> List[str]:
    inner = line.strip().strip("|")
    return [c.strip() for c in inner.split("|")]


def markdown_to_safe_html(text: str) -> str:
    """Convert Markdown into escaped HTML with real <h3>/<h4>, <ol>, <ul>, and <table>."""
    raw = strip_technical_leakage((text or "").strip())
    if not raw:
        return ""

    lines = raw.splitlines()
    html_parts: List[str] = []
    list_mode: Optional[str] = None  # "ul" | "ol" | None

    def _close_list() -> None:
        nonlocal list_mode
        if list_mode:
            html_parts.append(f"</{list_mode}>")
            list_mode = None

    i = 0
    n = len(lines)
    while i < n:
        stripped = lines[i].strip()
        if not stripped:
            _close_list()
            i += 1
            continue

        # Markdown Table
        if _is_table_row(stripped) and i + 1 < n and _is_table_separator(lines[i + 1]):
            _close_list()
            headers = _split_table_cells(stripped)
            i += 2
            rows: List[List[str]] = []
            while i < n and _is_table_row(lines[i]):
                rows.append(_split_table_cells(lines[i]))
                i += 1
            th_html = "".join(f"<th>{_inline(h)}</th>" for h in headers)
            body_html = ""
            for r in rows:
                padded = (r + [""] * len(headers))[: len(headers)]
                tds = "".join(f"<td>{_inline(c)}</td>" for c in padded)
                body_html += f"<tr>{tds}</tr>"
            html_parts.append(
                f'<div class="m46-table-wrap"><table class="table table-bordered table-sm">'
                f"<thead><tr>{th_html}</tr></thead><tbody>{body_html}</tbody></table></div>"
            )
            continue

        # Headings (# / ## -> h3, ### / #### -> h4)
        heading_match = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if heading_match:
            _close_list()
            level = len(heading_match.group(1))
            tag = "h3" if level <= 2 else "h4"
            html_parts.append(f"<{tag}>{_inline(heading_match.group(2).strip())}</{tag}>")
            i += 1
            continue

        # Unordered list
        if re.match(r"^[-*+•]\s+", stripped):
            if list_mode != "ul":
                _close_list()
                html_parts.append("<ul>")
                list_mode = "ul"
            item_txt = re.sub(r"^[-*+•]\s+", "", stripped)
            html_parts.append(f"<li>{_inline(item_txt)}</li>")
            i += 1
            continue

        # Ordered list
        if re.match(r"^\d+[.)]\s+", stripped):
            if list_mode != "ol":
                _close_list()
                html_parts.append("<ol>")
                list_mode = "ol"
            item_txt = re.sub(r"^\d+[.)]\s+", "", stripped)
            html_parts.append(f"<li>{_inline(item_txt)}</li>")
            i += 1
            continue

        _close_list()
        html_parts.append(f"<p>{_inline(stripped)}</p>")
        i += 1

    _close_list()
    return "".join(html_parts)
