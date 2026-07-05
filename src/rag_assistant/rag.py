from rag_assistant.domain import Citation, RagAnswer, RetrievedChunk
from rag_assistant.ports import AnswerGenerator, EmbeddingModel, VectorStore


class RagService:
    """Retrieval-augmented question answering service."""

    def __init__(
        self,
        embedding_model: EmbeddingModel,
        vector_store: VectorStore,
        answer_generator: AnswerGenerator,
    ) -> None:
        """Initialize RAG service."""
        self._embedding_model = embedding_model
        self._vector_store = vector_store
        self._answer_generator = answer_generator

    def answer(self, question: str, top_k: int) -> RagAnswer:
        """Answer a question using retrieved document chunks.

        Args:
            question: User question.
            top_k: Number of chunks to retrieve.

        Returns:
            Answer with citations and retrieval details.
        """
        if not question.strip():
            raise ValueError("question must not be empty")

        query_vector = self._embedding_model.embed_query(question)
        retrieved_chunks = self._vector_store.search(query_vector, top_k=top_k)
        answer = self._answer_generator.generate(question, retrieved_chunks)
        citations = _build_citations(retrieved_chunks)
        return RagAnswer(
            answer=answer,
            citations=citations,
            retrieved_chunks=retrieved_chunks,
        )


def _build_citations(chunks: list[RetrievedChunk]) -> list[Citation]:
    seen: set[tuple[str, int | None]] = set()
    citations: list[Citation] = []
    for retrieved in chunks:
        chunk = retrieved.chunk
        key = (chunk.source_name, chunk.page_number)
        if key in seen:
            continue
        seen.add(key)
        citations.append(
            Citation(
                source_name=chunk.source_name,
                page_number=chunk.page_number,
                score=retrieved.score,
            )
        )
    return citations
