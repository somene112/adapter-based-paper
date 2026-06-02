from __future__ import annotations

from pathlib import Path
import re
import io

import chardet
from docx import Document
from pypdf import PdfReader


SUPPORTED_EXTS = {".txt", ".pdf", ".docx"}


def normalize_text(s: str) -> str:
    s = (s or "").replace("\ufeff", "").replace("\u200b", "")
    # gộp whitespace
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_text_from_txt(path: Path) -> str:
    raw = path.read_bytes()
    enc = chardet.detect(raw).get("encoding") or "utf-8"
    try:
        return raw.decode(enc, errors="ignore")
    except Exception:
        return raw.decode("utf-8", errors="ignore")


def extract_text_from_docx(path: Path) -> str:
    doc = Document(str(path))
    parts = []
    for p in doc.paragraphs:
        if p.text and p.text.strip():
            parts.append(p.text.strip())
    return "\n".join(parts)


def extract_text_from_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    parts = []
    for page in reader.pages:
        t = page.extract_text() or ""
        if t.strip():
            parts.append(t.strip())
    return "\n".join(parts)


def extract_text(path: Path) -> str:
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTS:
        raise ValueError(f"Unsupported file type: {ext}. Supported: {sorted(SUPPORTED_EXTS)}")

    if ext == ".txt":
        text = extract_text_from_txt(path)
    elif ext == ".docx":
        text = extract_text_from_docx(path)
    elif ext == ".pdf":
        text = extract_text_from_pdf(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    text = normalize_text(text)
    if not text:
        raise ValueError("Extracted text is empty. (PDF could be scanned images -> need OCR)")
    return text
