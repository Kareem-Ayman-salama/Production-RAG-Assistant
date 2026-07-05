from pathlib import Path

import pytest

from rag_assistant.chunking import chunk_pages, normalize_text
from rag_assistant.domain import DocumentPage


def test_normalize_text_compacts_whitespace() -> None:
    """Whitespace is normalized before chunking."""
    assert normalize_text("hello\n\n   world") == "hello world"


def test_chunk_pages_creates_overlapping_chunks() -> None:
    """Chunks keep source metadata and overlap neighboring text."""
    page = DocumentPage(
        source_path=Path("policy.pdf"),
        source_name="policy.pdf",
        text="abcdefghijklmnopqrstuvwxyz",
        page_number=2,
    )

    chunks = chunk_pages([page], chunk_size=10, chunk_overlap=3)

    assert [chunk.text for chunk in chunks] == [
        "abcdefghij",
        "hijklmnopq",
        "opqrstuvwx",
        "vwxyz",
    ]
    assert chunks[0].source_name == "policy.pdf"
    assert chunks[0].page_number == 2


def test_chunk_pages_rejects_invalid_overlap() -> None:
    """Overlap must be smaller than chunk size."""
    with pytest.raises(ValueError, match="chunk_overlap"):
        chunk_pages([], chunk_size=100, chunk_overlap=100)
