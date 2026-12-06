"""Safe Markdown-to-HTML renderer supporting headings (h3/h4), lists (ul/ol), tables, and XSS escaping."""

from __future__ import annotations

import html
import re
from typing import List, Optional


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
    raw = (text or "").strip()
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
