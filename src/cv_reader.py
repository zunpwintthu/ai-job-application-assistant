from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader


def read_cv(filename: str, content: bytes) -> str:
    """Extract text from a TXT, PDF, or DOCX CV upload."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        text = content.decode("utf-8", errors="replace")
    elif suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif suffix == ".docx":
        document = Document(BytesIO(content))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    else:
        raise ValueError("Unsupported CV format. Upload a PDF, DOCX, or TXT file.")
    text = text.strip()
    if not text:
        raise ValueError("No readable text was found in this CV.")
    return text

