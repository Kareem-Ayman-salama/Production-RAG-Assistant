from typing import Protocol

from rag_assistant.domain import DocumentChunk, RetrievedChunk


class EmbeddingModel(Protocol):
    """Interface for text embedding models."""

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts."""

    def embed_query(self, text: str) -> list[float]:
        """Embed one query."""


class VectorStore(Protocol):
    """Interface for vector search persistence."""

    def upsert(self, chunks: list[DocumentChunk], vectors: list[list[float]]) -> None:
        """Persist chunks and vectors."""

    def search(self, query_vector: list[float], top_k: int) -> list[RetrievedChunk]:
        """Search similar chunks."""


class AnswerGenerator(Protocol):
    """Interface for answer generation."""

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> str:
        """Generate an answer from retrieved context."""
