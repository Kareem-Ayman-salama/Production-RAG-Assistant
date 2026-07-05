from qdrant_client import QdrantClient
from qdrant_client.http import models

from rag_assistant.domain import DocumentChunk, RetrievedChunk


class QdrantVectorStore:
    """Qdrant-backed vector store for document chunks."""

    def __init__(
        self,
        client: QdrantClient,
        collection_name: str,
        vector_size: int,
    ) -> None:
        """Initialize the vector store.

        Args:
            client: Qdrant client.
            collection_name: Qdrant collection name.
            vector_size: Embedding vector size.
        """
        self._client = client
        self._collection_name = collection_name
        self._vector_size = vector_size

    def ensure_collection(self) -> None:
        """Create the collection if it does not exist."""
        collections = self._client.get_collections().collections
        names = {collection.name for collection in collections}
        if self._collection_name in names:
            return

        self._client.create_collection(
            collection_name=self._collection_name,
            vectors_config=models.VectorParams(
                size=self._vector_size,
                distance=models.Distance.COSINE,
            ),
        )

    def upsert(self, chunks: list[DocumentChunk], vectors: list[list[float]]) -> None:
        """Upsert document chunks and vectors.

        Args:
            chunks: Chunks to persist.
            vectors: Embedding vectors aligned with chunks.
        """
        if len(chunks) != len(vectors):
            raise ValueError("chunks and vectors must have the same length")

        self.ensure_collection()
        points = [
            models.PointStruct(
                id=chunk.chunk_id,
                vector=vector,
                payload={
                    "text": chunk.text,
                    "source_name": chunk.source_name,
                    "source_path": chunk.source_path,
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index,
                },
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
        if points:
            self._client.upsert(
                collection_name=self._collection_name,
                points=points,
            )

    def search(self, query_vector: list[float], top_k: int) -> list[RetrievedChunk]:
        """Search for similar document chunks.

        Args:
            query_vector: Query embedding vector.
            top_k: Number of chunks to return.

        Returns:
            Retrieved chunks sorted by score.
        """
        self.ensure_collection()
        if hasattr(self._client, "search"):
            results = self._client.search(
                collection_name=self._collection_name,
                query_vector=query_vector,
                limit=top_k,
                with_payload=True,
            )
        else:
            response = self._client.query_points(
                collection_name=self._collection_name,
                query=query_vector,
                limit=top_k,
                with_payload=True,
            )
            results = response.points
        return [_result_to_chunk(result) for result in results]


def _result_to_chunk(result: models.ScoredPoint) -> RetrievedChunk:
    payload = result.payload or {}
    chunk = DocumentChunk(
        chunk_id=str(result.id),
        text=str(payload.get("text", "")),
        source_name=str(payload.get("source_name", "")),
        source_path=str(payload.get("source_path", "")),
        page_number=payload.get("page_number"),
        chunk_index=int(payload.get("chunk_index", 0)),
    )
    return RetrievedChunk(chunk=chunk, score=float(result.score))
