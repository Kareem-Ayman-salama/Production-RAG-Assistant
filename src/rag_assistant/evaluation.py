from dataclasses import dataclass

from rag_assistant.rag import RagService


@dataclass(frozen=True)
class EvaluationExample:
    """One evaluation question and expected source list."""

    question: str
    expected_sources: list[str]


@dataclass(frozen=True)
class EvaluationResult:
    """Aggregated evaluation metrics."""

    total: int
    retrieval_hit_rate: float
    grounded_answer_rate: float


def evaluate_rag(
    rag_service: RagService,
    examples: list[EvaluationExample],
    top_k: int,
) -> EvaluationResult:
    """Evaluate retrieval hit rate and answer grounding.

    Args:
        rag_service: RAG service to evaluate.
        examples: Evaluation examples.
        top_k: Retrieval depth.

    Returns:
        Aggregated metrics.
    """
    if not examples:
        return EvaluationResult(
            total=0,
            retrieval_hit_rate=0.0,
            grounded_answer_rate=0.0,
        )

    retrieval_hits = 0
    grounded_answers = 0
    for example in examples:
        result = rag_service.answer(example.question, top_k=top_k)
        retrieved_sources = {
            retrieved.chunk.source_name for retrieved in result.retrieved_chunks
        }
        if not example.expected_sources or retrieved_sources.intersection(
            example.expected_sources
        ):
            retrieval_hits += 1
        if result.citations and "do not know" not in result.answer.lower():
            grounded_answers += 1

    total = len(examples)
    return EvaluationResult(
        total=total,
        retrieval_hit_rate=retrieval_hits / total,
        grounded_answer_rate=grounded_answers / total,
    )
