"""Read text from supported Finance documents."""

from pathlib import Path
from typing import TypedDict

import fitz
from docx import Document


class ExtractedSection(TypedDict):
    source: str
    file_type: str
    page: int | None
    text: str


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def discover_documents(directory: Path) -> list[Path]:
    """Return supported files in a directory, sorted by filename."""
    if not directory.exists():
        raise FileNotFoundError(f"Document directory does not exist: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"Document path is not a directory: {directory}")

    return sorted(
        (path for path in directory.iterdir()
         if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS),
        key=lambda path: path.name.lower(),
    )


def extract_pdf(path: Path) -> list[ExtractedSection]:
    """Extract one section per PDF page, preserving one-based page numbers."""
    sections: list[ExtractedSection] = []
    with fitz.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            sections.append({
                "source": path.name,
                "file_type": "pdf",
                "page": page_number,
                "text": page.get_text(),
            })
    return sections


def extract_docx(path: Path) -> list[ExtractedSection]:
    """Extract non-empty paragraphs; DOCX pagination is not stable metadata."""
    document = Document(path)
    return [
        {"source": path.name, "file_type": "docx", "page": None, "text": paragraph.text}
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]


def extract_document(path: Path) -> list[ExtractedSection]:
    """Extract a supported document based on its extension."""
    extension = path.suffix.lower()
    if extension == ".pdf":
        return extract_pdf(path)
    if extension == ".docx":
        return extract_docx(path)
    raise ValueError(f"Unsupported document type: {path.suffix}")
