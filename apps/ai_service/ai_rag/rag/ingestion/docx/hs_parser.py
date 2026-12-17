"""Specialized parser for HS Nomenclature and Tariff Schedules (e.g. TT31/2022/TT-BTC).
Builds complete AST hierarchy: Part -> Chapter -> Note -> Heading -> Subheading -> AHTN8.
"""

import re
from typing import Optional

from rag.ingestion.docx.ast_models import ASTNode, DocType, NodeType, SourceLocation
from rag.ingestion.docx.openxml_reader import RawDocumentPackage, RawParagraph, RawTable


class HSParser:
    """Extracts hierarchical HS nomenclature tree from OpenXML document packages."""

    _DASH_WEIGHTS = {"-": 1, "\u2013": 2, "\u2014": 3}

    @classmethod
    def _dash_depth(cls, text: str) -> tuple[int, str]:
        """Compute TT31 hierarchy dash depth (-=1, –=2, —=3) and stripped description."""
        if not text:
            return 0, ""
        m = re.match(r"^\s*((?:[-–—]\s*)+)(.*)$", text)
        if not m:
            return 0, text.strip()
        prefix = m.group(1)
        depth = sum(cls._DASH_WEIGHTS.get(ch, 0) for ch in prefix)
        return depth, m.group(2).strip()

    @staticmethod
    def _unique_id(base_id: str, seen_ids: set[str], fallback_suffix: int) -> str:
        candidate = base_id
        if candidate in seen_ids:
            candidate = f"{base_id}_{fallback_suffix}"
        seen_ids.add(candidate)
        return candidate

    @classmethod
    def extract_document_header(cls, pkg: RawDocumentPackage) -> tuple[Optional[str], Optional[str]]:
        """Best-effort extraction of (document_no, title) from leading DOCX paragraphs."""
        doc_no: Optional[str] = None
        doc_title: Optional[str] = None

        for block in pkg.blocks:
            if isinstance(block, RawTable):
                break
            if not isinstance(block, RawParagraph):
                continue
            text = block.text.strip()
            if not text:
                continue
            if doc_title is None and not re.match(
                r"^(?:PHẦN|PHẢN|CHƯƠNG|Chú\s+giải)\b", text, re.IGNORECASE
            ):
                doc_title = text

            m = re.search(
                r"(?:THÔNG\s+TƯ|NGHỊ\s+ĐỊNH|QUYẾT\s+ĐỊNH|VBHN)?\s*(?:SỐ\s*)?(\d+/\d{4}/[A-ZĐa-zđ0-9\-]+)",
                text,
                re.IGNORECASE,
            )
            if m:
                doc_no = m.group(1).upper()
                break
            if block.block_index > 12:
                break

        return doc_no, doc_title

    @classmethod
    def parse(cls, pkg: RawDocumentPackage) -> list[ASTNode]:
        nodes: list[ASTNode] = []
        node_order = 0
        seen_ids: set[str] = set()

        # Stack trackers
        current_part: Optional[ASTNode] = None
        current_chapter: Optional[ASTNode] = None
        current_heading: Optional[ASTNode] = None
        # Stack of subheadings / branch contexts based on dash depth: dict[depth, ASTNode]
        subheading_stack: dict[int, ASTNode] = {}

        in_notes_section = False
        note_type = NodeType.CHAPTER_NOTE
        note_counter = 0

        def _ensure_heading(h_code: str, block_index: int) -> ASTNode:
            nonlocal current_heading, node_order
            if current_heading and current_heading.code == h_code:
                return current_heading
            existing_h = next(
                (n for n in nodes if n.node_type == NodeType.HEADING and n.code == h_code),
                None,
            )
            if existing_h:
                current_heading = existing_h
            else:
                node_order += 1
                parent_chap_id = current_chapter.id if current_chapter else None
                chap_bc = (
                    current_chapter.breadcrumb
                    if current_chapter
                    else f"Chương {h_code[:2]}"
                )
                sec_code = current_part.code if current_part else None
                current_heading = ASTNode(
                    id=cls._unique_id(f"heading_{h_code}", seen_ids, node_order),
                    node_type=NodeType.HEADING,
                    node_level=4,
                    node_order=node_order,
                    canonical_anchor=f"Heading-{h_code}",
                    code=h_code,
                    title=f"Nhóm {h_code}",
                    source_text=f"Nhóm {h_code}",
                    source_location=SourceLocation(block_index=block_index),
                    breadcrumb=f"{chap_bc} > Nhóm {h_code}",
                    parent_id=parent_chap_id,
                    metadata={
                        "heading": h_code,
                        "chapter": h_code[:2],
                        "section": sec_code,
                    },
                )
                nodes.append(current_heading)
            subheading_stack.clear()
            return current_heading

        for block in pkg.blocks:
            if isinstance(block, RawParagraph):
                text = block.text.strip()
                if not text:
                    continue

                # Check for Part (Phần)
                part_match = re.match(
                    r"^(?:PHẦN|PHẢN)\s+([IVXLCDM]+)(?:[\s:–—\-]+(.*))?$", text, re.IGNORECASE
                )
                if part_match:
                    part_num = part_match.group(1).upper()
                    part_title = (part_match.group(2) or "").strip()
                    node_order += 1
                    current_part = ASTNode(
                        id=cls._unique_id(f"part_{part_num}", seen_ids, node_order),
                        node_type=NodeType.PART,
                        node_level=1,
                        node_order=node_order,
                        canonical_anchor=f"Section-{part_num}",
                        code=part_num,
                        title=f"Phần {part_num}: {part_title}" if part_title else f"Phần {part_num}",
                        source_text=text,
                        source_location=SourceLocation(block_index=block.block_index),
                        breadcrumb=f"Phần {part_num}",
                        metadata={"section": part_num},
                    )
                    nodes.append(current_part)
                    current_chapter = None
                    current_heading = None
                    subheading_stack.clear()
                    in_notes_section = False
                    note_counter = 0
                    continue

                # Check for Chapter (Chương)
                chap_match = re.match(r"^CHƯƠNG\s+(\d+)(?:[\s:–—\-]+(.*))?$", text, re.IGNORECASE)
                if chap_match:
                    chap_num = chap_match.group(1).zfill(2)
                    chap_title = (chap_match.group(2) or text).strip()
                    node_order += 1
                    parent_id = current_part.id if current_part else None
                    breadcrumb = (
                        f"{current_part.breadcrumb} > Chương {chap_num}"
                        if current_part
                        else f"Chương {chap_num}"
                    )
                    sec_code = current_part.code if current_part else None
                    current_chapter = ASTNode(
                        id=cls._unique_id(f"chap_{chap_num}", seen_ids, node_order),
                        node_type=NodeType.CHAPTER,
                        node_level=2,
                        node_order=node_order,
                        canonical_anchor=f"Chapter-{chap_num}",
                        code=chap_num,
                        title=f"Chương {chap_num}: {chap_title}",
                        source_text=text,
                        source_location=SourceLocation(block_index=block.block_index),
                        breadcrumb=breadcrumb,
                        parent_id=parent_id,
                        metadata={"chapter": chap_num, "section": sec_code},
                    )
                    nodes.append(current_chapter)
                    current_heading = None
                    subheading_stack.clear()
                    in_notes_section = False
                    note_counter = 0
                    continue

                # Check for Subheading Notes header first
                if re.match(r"^Chú\s+giải\s+phân\s+nhóm[\.:\s]*$", text, re.IGNORECASE):
                    in_notes_section = True
                    note_type = NodeType.SUBHEADING_NOTE
                    note_counter = 0
                    continue

                # Check for Section / Chapter Notes header
                if re.match(r"^(Chú\s+giải|Chú\s+giải\s+bổ\s+sung|Ghi\s+chú)[\.:\s]*$", text, re.IGNORECASE):
                    in_notes_section = True
                    note_type = (
                        NodeType.CHAPTER_NOTE if current_chapter else NodeType.SECTION_NOTE
                    )
                    note_counter = 0
                    continue

                # If in notes section, each numbered note or paragraph is a Note node
                if in_notes_section:
                    # If we encounter a Heading code, exit notes section
                    if re.match(r"^\d{2}\.\d{2}\b", text):
                        in_notes_section = False
                    else:
                        node_order += 1
                        note_counter += 1
                        parent_id = (
                            current_chapter.id
                            if current_chapter
                            else (current_part.id if current_part else None)
                        )
                        sec_code = current_part.code if current_part else None
                        chap_code = current_chapter.code if current_chapter else None
                        scope_tag = chap_code or sec_code or "doc"
                        if note_type == NodeType.SUBHEADING_NOTE:
                            note_label = "Chú giải phân nhóm"
                            anchor = f"subnote_{scope_tag}_{note_counter}"
                        elif note_type == NodeType.CHAPTER_NOTE:
                            note_label = f"Chú giải Chương {chap_code or ''}".strip()
                            anchor = f"{scope_tag}_{note_counter}"
                        else:
                            note_label = f"Chú giải Phần {sec_code or ''}".strip()
                            anchor = f"{scope_tag}_{note_counter}"
                        breadcrumb = (
                            f"{current_chapter.breadcrumb} > {note_label}"
                            if current_chapter
                            else note_label
                        )
                        note_node = ASTNode(
                            id=cls._unique_id(f"note_{block.block_index}", seen_ids, node_order),
                            node_type=note_type,
                            node_level=3,
                            node_order=node_order,
                            canonical_anchor=anchor,
                            title=f"{note_label} ({note_counter})",
                            source_text=text,
                            source_location=SourceLocation(block_index=block.block_index),
                            breadcrumb=breadcrumb,
                            parent_id=parent_id,
                            metadata={
                                "section": sec_code,
                                "chapter": chap_code,
                                "note_type": note_type.value,
                            },
                        )
                        nodes.append(note_node)
                        continue

                # Check for explicit Heading in paragraph: e.g. "84.01 — Lò phản ứng..." or "86.06\tToa xe..."
                heading_match = re.match(
                    r"^(\d{2}\.\d{2}|\d{4})(?:[\s\t]*[-–—:]|\t+)\s*(.+)$", text
                )
                if heading_match:
                    h_code = heading_match.group(1).replace(".", "").strip()
                    if current_heading and current_heading.code == h_code:
                        continue
                    raw_title = heading_match.group(2).strip()
                    h_title = raw_title.split("\t")[0].strip()
                    node_order += 1
                    parent_id = current_chapter.id if current_chapter else None
                    breadcrumb = (
                        f"{current_chapter.breadcrumb} > Nhóm {h_code}"
                        if current_chapter
                        else f"Nhóm {h_code}"
                    )
                    sec_code = current_part.code if current_part else None
                    current_heading = ASTNode(
                        id=cls._unique_id(f"heading_{h_code}", seen_ids, node_order),
                        node_type=NodeType.HEADING,
                        node_level=4,
                        node_order=node_order,
                        canonical_anchor=f"Heading-{h_code}",
                        code=h_code,
                        title=f"Nhóm {h_code}: {h_title}",
                        source_text=text,
                        source_location=SourceLocation(block_index=block.block_index),
                        breadcrumb=breadcrumb,
                        parent_id=parent_id,
                        metadata={
                            "heading": h_code,
                            "chapter": h_code[:2],
                            "section": sec_code,
                        },
                    )
                    nodes.append(current_heading)
                    subheading_stack.clear()
                    continue

            elif isinstance(block, RawTable):
                in_notes_section = False
                sec_code = current_part.code if current_part else None
                # Process tariff rows in table
                for r_idx, row in enumerate(block.rows):
                    if not row:
                        continue
                    cells = [c.text.strip() for c in row]
                    if not any(cells):
                        continue

                    raw_code_cell = cells[0]
                    desc_cell = cells[1] if len(cells) > 1 else ""
                    unit_cell = cells[2] if len(cells) > 2 else ""

                    cleaned_code = raw_code_cell.replace(".", "").strip()
                    dash_count, clean_desc = cls._dash_depth(desc_cell)

                    # If cell 0 has 4-digit code (Heading)
                    if len(cleaned_code) == 4 and cleaned_code.isdigit():
                        node_order += 1
                        parent_id = current_chapter.id if current_chapter else None
                        breadcrumb = (
                            f"{current_chapter.breadcrumb} > Nhóm {cleaned_code}"
                            if current_chapter
                            else f"Nhóm {cleaned_code}"
                        )
                        current_heading = ASTNode(
                            id=cls._unique_id(f"heading_{cleaned_code}", seen_ids, node_order),
                            node_type=NodeType.HEADING,
                            node_level=4,
                            node_order=node_order,
                            canonical_anchor=f"Heading-{cleaned_code}",
                            code=cleaned_code,
                            title=f"Nhóm {cleaned_code}: {desc_cell}",
                            source_text=f"{raw_code_cell} — {desc_cell}",
                            source_location=SourceLocation(
                                block_index=block.block_index,
                                table_index=block.block_index,
                                row_index=r_idx,
                            ),
                            breadcrumb=breadcrumb,
                            parent_id=parent_id,
                            metadata={
                                "heading": cleaned_code,
                                "chapter": cleaned_code[:2],
                                "section": sec_code,
                            },
                        )
                        nodes.append(current_heading)
                        subheading_stack.clear()
                        continue

                    # If cell 0 has 8-digit code (AHTN 8)
                    if len(cleaned_code) == 8 and cleaned_code.isdigit():
                        h_code = cleaned_code[:4]
                        _ensure_heading(h_code, block.block_index)

                        node_order += 1
                        parent_sub = None
                        if dash_count > 0:
                            for d in sorted(subheading_stack.keys(), reverse=True):
                                if d < dash_count:
                                    cand = subheading_stack[d]
                                    if not cand.code or cleaned_code.startswith(cand.code):
                                        parent_sub = cand
                                        break
                        if parent_sub is None and subheading_stack:
                            cand = subheading_stack.get(max(subheading_stack.keys(), default=-1))
                            if cand and (not cand.code or cleaned_code.startswith(cand.code)):
                                parent_sub = cand

                        parent_id = (
                            parent_sub.id
                            if parent_sub
                            else (current_heading.id if current_heading else None)
                        )
                        parent_bc = (
                            parent_sub.breadcrumb
                            if parent_sub
                            else (
                                current_heading.breadcrumb
                                if current_heading
                                else f"Chương {cleaned_code[:2]}"
                            )
                        )
                        breadcrumb = f"{parent_bc} > {cleaned_code}: {clean_desc}"

                        entry_node = ASTNode(
                            id=cls._unique_id(f"ahtn_{cleaned_code}", seen_ids, node_order),
                            node_type=NodeType.AHTN_ENTRY,
                            node_level=8,
                            node_order=node_order,
                            canonical_anchor=f"AHTN-{cleaned_code}",
                            code=cleaned_code,
                            title=clean_desc,
                            source_text=f"{raw_code_cell} — {desc_cell}"
                            + (f" [{unit_cell}]" if unit_cell else ""),
                            source_location=SourceLocation(
                                block_index=block.block_index,
                                table_index=block.block_index,
                                row_index=r_idx,
                            ),
                            breadcrumb=breadcrumb,
                            parent_id=parent_id,
                            metadata={
                                "ahtn8": cleaned_code,
                                "hs6": cleaned_code[:6],
                                "heading": cleaned_code[:4],
                                "chapter": cleaned_code[:2],
                                "section": sec_code,
                                "unit": unit_cell,
                                "dash_count": dash_count,
                                "dash_depth": dash_count,
                            },
                        )
                        nodes.append(entry_node)
                        continue

                    # 6-digit explicit Subheading OR uncoded dash-indented BranchContext
                    is_hs6 = len(cleaned_code) == 6 and cleaned_code.isdigit()
                    is_branch_ctx = not cleaned_code and dash_count > 0 and bool(clean_desc)
                    if is_hs6 or is_branch_ctx:
                        if is_hs6:
                            _ensure_heading(cleaned_code[:4], block.block_index)

                        node_order += 1
                        parent_sub = None
                        for d in sorted(subheading_stack.keys(), reverse=True):
                            if d < dash_count:
                                cand = subheading_stack[d]
                                if not cand.code or not cleaned_code or cleaned_code.startswith(cand.code):
                                    parent_sub = cand
                                    break

                        parent_id = (
                            parent_sub.id
                            if parent_sub
                            else (current_heading.id if current_heading else None)
                        )
                        parent_bc = (
                            parent_sub.breadcrumb
                            if parent_sub
                            else (
                                current_heading.breadcrumb
                                if current_heading
                                else "Biểu thuế"
                            )
                        )
                        breadcrumb = f"{parent_bc} > {clean_desc}"
                        chap_code = (
                            cleaned_code[:2]
                            if is_hs6
                            else (current_chapter.code if current_chapter else (current_heading.code[:2] if current_heading and current_heading.code else None))
                        )
                        head_code = (
                            cleaned_code[:4]
                            if is_hs6
                            else (current_heading.code if current_heading else None)
                        )

                        if is_hs6:
                            sub_node = ASTNode(
                                id=cls._unique_id(f"sub_{cleaned_code}", seen_ids, node_order),
                                node_type=NodeType.SUBHEADING,
                                node_level=6,
                                node_order=node_order,
                                canonical_anchor=f"Subheading-{cleaned_code}",
                                code=cleaned_code,
                                title=clean_desc,
                                source_text=f"{raw_code_cell} {desc_cell}".strip(),
                                source_location=SourceLocation(
                                    block_index=block.block_index,
                                    table_index=block.block_index,
                                    row_index=r_idx,
                                ),
                                breadcrumb=breadcrumb,
                                parent_id=parent_id,
                                metadata={
                                    "hs6": cleaned_code,
                                    "heading": head_code,
                                    "chapter": chap_code,
                                    "section": sec_code,
                                    "dash_count": dash_count,
                                    "dash_depth": dash_count,
                                },
                            )
                        else:
                            scope_tag = head_code or chap_code or "doc"
                            sub_node = ASTNode(
                                id=cls._unique_id(
                                    f"ctx_{scope_tag}_d{dash_count}_{node_order}",
                                    seen_ids,
                                    node_order,
                                ),
                                node_type=NodeType.BRANCH_CONTEXT,
                                node_level=5,
                                node_order=node_order,
                                canonical_anchor=f"ctx_{scope_tag}_{node_order}",
                                code=None,
                                title=clean_desc,
                                source_text=desc_cell.strip(),
                                source_location=SourceLocation(
                                    block_index=block.block_index,
                                    table_index=block.block_index,
                                    row_index=r_idx,
                                ),
                                breadcrumb=breadcrumb,
                                parent_id=parent_id,
                                metadata={
                                    "hs6": None,
                                    "heading": head_code,
                                    "chapter": chap_code,
                                    "section": sec_code,
                                    "role": "context",
                                    "dash_count": dash_count,
                                    "dash_depth": dash_count,
                                },
                            )
                        nodes.append(sub_node)
                        subheading_stack = {
                            d: s for d, s in subheading_stack.items() if d < dash_count
                        }
                        subheading_stack[dash_count] = sub_node

        return nodes
