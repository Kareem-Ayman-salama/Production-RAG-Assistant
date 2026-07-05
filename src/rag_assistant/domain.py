from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DocumentPage:
    """A single extracted document page or section."""

    source_path: Path
    source_name: str
    text: str
    page_number: int | None


@dataclass(frozen=True)
class DocumentChunk:
    """A chunk prepared for vector search."""

    chunk_id: str
    text: str
    source_name: str
    source_path: str
    page_number: int | None
    chunk_index: int


@dataclass(frozen=True)
class RetrievedChunk:
    """A chunk returned from vector search."""

    chunk: DocumentChunk
    score: float


@dataclass(frozen=True)
class Citation:
    """A source citation attached to an answer."""

    source_name: str
    page_number: int | None
    score: float


@dataclass(frozen=True)
class RagAnswer:
    """Final RAG response with supporting citations."""

    answer: str
    citations: list[Citation]
    retrieved_chunks: list[RetrievedChunk]
