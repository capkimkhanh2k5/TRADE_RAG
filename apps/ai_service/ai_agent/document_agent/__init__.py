"""M3 Document Intelligence AI Agent (OCR entity extraction)."""

from __future__ import annotations

from .ocr_extractor import extract_entities, normalize_extracted_doc

__all__ = ["extract_entities", "normalize_extracted_doc"]
