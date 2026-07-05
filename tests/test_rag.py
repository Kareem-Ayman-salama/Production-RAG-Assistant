from rag_assistant.domain import DocumentChunk, RetrievedChunk
from rag_assistant.ports import AnswerGenerator, EmbeddingModel
from rag_assistant.rag import RagService


class FakeEmbeddingModel(EmbeddingModel):
    """Deterministic embedding model for tests."""

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return simple embeddings."""
        return [[float(len(text))] for text in texts]

    def embed_query(self, text: str) -> list[float]:
        """Return query embedding."""
        return [float(len(text))]


class FakeVectorStore:
    """Vector store test double."""

    def __init__(self) -> None:
        """Initialize fake store."""
        self.last_top_k: int | None = None

    def search(self, query_vector: list[float], top_k: int) -> list[RetrievedChunk]:
        """Return one retrieved chunk."""
        self.last_top_k = top_k
        chunk = DocumentChunk(
            chunk_id="chunk-1",
            text="Refunds are available within 30 days.",
            source_name="policy.pdf",
            source_path="policy.pdf",
            page_number=1,
            chunk_index=0,
        )
        return [RetrievedChunk(chunk=chunk, score=0.91)]


class FakeAnswerGenerator(AnswerGenerator):
    """Answer generator test double."""

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> str:
        """Return a deterministic answer."""
        return f"Answered from {chunks[0].chunk.source_name}"


def test_rag_service_returns_answer_and_citations() -> None:
    """RAG service wires retrieval, generation, and citations."""
    vector_store = FakeVectorStore()
    service = RagService(
        embedding_model=FakeEmbeddingModel(),
        vector_store=vector_store,
        answer_generator=FakeAnswerGenerator(),
    )

    result = service.answer("What is the refund policy?", top_k=3)

    assert result.answer == "Answered from policy.pdf"
    assert result.citations[0].source_name == "policy.pdf"
    assert result.citations[0].page_number == 1
    assert vector_store.last_top_k == 3
