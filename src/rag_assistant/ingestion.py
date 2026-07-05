from pathlib import Path

from rag_assistant.chunking import chunk_pages
from rag_assistant.loaders import load_document
from rag_assistant.ports import EmbeddingModel, VectorStore


class DocumentIngestionService:
    """Coordinates document loading, chunking, embedding, and persistence."""

    def __init__(
        self,
        embedding_model: EmbeddingModel,
        vector_store: VectorStore,
        chunk_size: int,
        chunk_overlap: int,
    ) -> None:
        """Initialize the ingestion service."""
        self._embedding_model = embedding_model
        self._vector_store = vector_store
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def ingest_paths(self, paths: list[Path]) -> int:
        """Ingest documents from filesystem paths.

        Args:
            paths: Document paths.

        Returns:
            Number of chunks indexed.
        """
        all_chunks = []
        for path in paths:
            pages = load_document(path)
            all_chunks.extend(
                chunk_pages(
                    pages=pages,
                    chunk_size=self._chunk_size,
                    chunk_overlap=self._chunk_overlap,
                )
            )

        if not all_chunks:
            return 0

        vectors = self._embedding_model.embed_texts([chunk.text for chunk in all_chunks])
        self._vector_store.upsert(all_chunks, vectors)
        return len(all_chunks)
