"""Turns an uploaded resume file (PDF or plain text) into raw text."""
from __future__ import annotations

import io

import fitz  # PyMuPDF
import pdfplumber


class UnsupportedFileError(ValueError):
    pass


def extract_text(filename: str, content: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return _extract_pdf_text(content)
    if lower.endswith(".txt"):
        return content.decode("utf-8", errors="ignore")
    raise UnsupportedFileError(
        f"Unsupported file type for '{filename}'. Please upload a .pdf or .txt resume."
    )


def _extract_pdf_text(content: bytes) -> str:
    plumber_text = _extract_with_pdfplumber(content)
    if _is_well_spaced(plumber_text):
        return plumber_text

    # pdfplumber sometimes drops space characters entirely on PDFs where
    # words are positioned by glyph coordinates rather than encoded with
    # real spaces (common with design-tool exports). PyMuPDF infers spaces
    # from horizontal gaps between glyphs and often recovers cleanly here.
    mupdf_text = _extract_with_pymupdf(content)
    if _is_well_spaced(mupdf_text):
        return mupdf_text

    candidates = [t for t in (plumber_text, mupdf_text) if t.strip()]
    if not candidates:
        return ""
    return min(candidates, key=_avg_token_length)


def _avg_token_length(text: str) -> float:
    tokens = text.split()
    return sum(len(t) for t in tokens) / len(tokens) if tokens else 0.0


def _is_well_spaced(text: str) -> bool:
    """Heuristic: normal resume text averages ~4-8 chars per whitespace-
    separated token. A much higher average means words got merged together
    because spaces were lost during extraction."""
    return bool(text.strip()) and _avg_token_length(text) <= 12


def _extract_with_pdfplumber(content: bytes) -> str:
    try:
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        return ""


def _extract_with_pymupdf(content: bytes) -> str:
    try:
        with fitz.open(stream=content, filetype="pdf") as doc:
            return "\n".join(page.get_text() for page in doc)
    except Exception:
        return ""
