from rag_assistant.domain import Citation, DocumentChunk, RagAnswer, RetrievedChunk
from rag_assistant.evaluation import EvaluationExample, evaluate_rag


class FakeRagService:
    """RAG service test double."""

    def answer(self, question: str, top_k: int) -> RagAnswer:
        """Return a deterministic grounded answer."""
        chunk = DocumentChunk(
            chunk_id="chunk-1",
            text="The policy allows refunds.",
            source_name="policy.pdf",
            source_path="policy.pdf",
            page_number=1,
            chunk_index=0,
        )
        retrieved = RetrievedChunk(chunk=chunk, score=0.9)
        return RagAnswer(
            answer="Refunds are allowed.",
            citations=[Citation(source_name="policy.pdf", page_number=1, score=0.9)],
            retrieved_chunks=[retrieved],
        )


def test_evaluate_rag_computes_basic_metrics() -> None:
    """Evaluation computes retrieval and grounding rates."""
    examples = [
        EvaluationExample(
            question="What is the refund policy?",
            expected_sources=["policy.pdf"],
        )
    ]

    result = evaluate_rag(
        rag_service=FakeRagService(),
        examples=examples,
        top_k=5,
    )

    assert result.total == 1
    assert result.retrieval_hit_rate == 1.0
    assert result.grounded_answer_rate == 1.0
