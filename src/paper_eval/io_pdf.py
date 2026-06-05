from __future__ import annotations

from pathlib import Path
from typing import Any

from pypdf import PdfReader

from .text_cleaner import clean_pdf_text
from .utils import attachment_from_path, paper_id_from_path


def extract_pdf(pdf_path: str | Path) -> dict[str, Any]:
    path = Path(pdf_path)
    page_texts: list[str] = []
    error = ""
    page_count = 0
    try:
        reader = PdfReader(str(path))
        page_count = len(reader.pages)
        for page in reader.pages:
            try:
                page_texts.append(page.extract_text() or "")
            except Exception as exc:  # pragma: no cover
                page_texts.append("")
                error = f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    text, cleaned_pages = clean_pdf_text(page_texts)
    text_chars = len(text.strip())
    return {
        "paper_id": paper_id_from_path(path),
        "file_name": path.name,
        "path": str(path),
        "attachment": attachment_from_path(path),
        "file_size": path.stat().st_size if path.exists() else 0,
        "page_count": page_count,
        "page_texts": cleaned_pages,
        "text": text,
        "text_chars": text_chars,
        "readable_text": text_chars > 100,
        "needs_ocr": text_chars <= 100,
        "extract_error": error,
    }


def audit_pdf(pdf_path: str | Path) -> dict[str, Any]:
    data = extract_pdf(pdf_path)
    return {
        "paper_id": data["paper_id"],
        "file_name": data["file_name"],
        "path": data["path"],
        "attachment": data["attachment"],
        "file_size": data["file_size"],
        "page_count": data["page_count"],
        "text_chars": data["text_chars"],
        "readable_text": data["readable_text"],
        "needs_ocr": data["needs_ocr"],
        "extract_error": data["extract_error"],
    }
