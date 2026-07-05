import argparse
import json
from pathlib import Path

from rag_assistant.config import get_settings
from rag_assistant.embeddings import HashingEmbeddingModel, SentenceTransformerEmbeddingModel
from rag_assistant.evaluation import EvaluationExample, evaluate_rag
from rag_assistant.llm import ExtractiveAnswerGenerator, OpenAIAnswerGenerator
from rag_assistant.qdrant import create_qdrant_client
from rag_assistant.rag import RagService
from rag_assistant.vector_store import QdrantVectorStore


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Evaluate the RAG pipeline.")
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("eval/questions.jsonl"),
        help="JSONL file with question and expected_sources fields.",
    )
    return parser.parse_args()


def load_examples(path: Path) -> list[EvaluationExample]:
    """Load evaluation examples from JSONL."""
    examples: list[EvaluationExample] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            payload = json.loads(line)
            examples.append(
                EvaluationExample(
                    question=str(payload["question"]),
                    expected_sources=list(payload.get("expected_sources", [])),
                )
            )
    return examples


def main() -> None:
    """Run RAG evaluation from the command line."""
    args = parse_args()
    settings = get_settings()
    if settings.embedding_provider == "hashing":
        embedding_model = HashingEmbeddingModel(settings.embedding_dimension)
    else:
        embedding_model = SentenceTransformerEmbeddingModel(settings.embedding_model_name)
    vector_store = QdrantVectorStore(
        client=create_qdrant_client(settings),
        collection_name=settings.qdrant_collection,
        vector_size=settings.embedding_dimension,
    )
    if settings.openai_api_key:
        answer_generator = OpenAIAnswerGenerator(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            max_context_chars=settings.max_context_chars,
        )
    else:
        answer_generator = ExtractiveAnswerGenerator()

    rag_service = RagService(
        embedding_model=embedding_model,
        vector_store=vector_store,
        answer_generator=answer_generator,
    )
    examples = load_examples(args.dataset)
    result = evaluate_rag(rag_service, examples, top_k=settings.top_k)
    print(json.dumps(result.__dict__, indent=2))


if __name__ == "__main__":
    main()
