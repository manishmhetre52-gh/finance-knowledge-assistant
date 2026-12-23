"""Clean extracted sections and split them into traceable text chunks."""

import re
from typing import TypedDict

from app.ingestion.extract import ExtractedSection


class TextChunk(TypedDict):
    source: str
    file_type: str
    page: int | None
    chunk_index: int
    text: str


def clean_text(text: str) -> str:
    """Normalize whitespace while retaining paragraph breaks."""
    text = text.replace("\u00a0", " ")
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def chunk_section(
    section: ExtractedSection,
    chunk_size: int = 200,
    overlap: int = 30,
) -> list[TextChunk]:
    """Split a section into word-count chunks, retaining source metadata."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")

    text = clean_text(section["text"])
    words = text.split()
    if not words:
        return []

    step = chunk_size - overlap
    chunks: list[TextChunk] = []
    for start in range(0, len(words), step):
        chunk_words = words[start : start + chunk_size]
        chunks.append({
            "source": section["source"],
            "file_type": section["file_type"],
            "page": section["page"],
            "chunk_index": len(chunks),
            "text": " ".join(chunk_words),
        })
        if start + chunk_size >= len(words):
            break
    return chunks


def chunk_sections(
    sections: list[ExtractedSection],
    chunk_size: int = 200,
    overlap: int = 30,
) -> list[TextChunk]:
    """Clean and chunk all extracted sections in order."""
    chunks: list[TextChunk] = []
    for section in sections:
        chunks.extend(chunk_section(section, chunk_size, overlap))
    return chunks
