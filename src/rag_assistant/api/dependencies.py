from functools import lru_cache

from rag_assistant.config import Settings, get_settings
from rag_assistant.embeddings import HashingEmbeddingModel, SentenceTransformerEmbeddingModel
from rag_assistant.ingestion import DocumentIngestionService
from rag_assistant.llm import (
    ExtractiveAnswerGenerator,
    OpenAIAnswerGenerator,
)
from rag_assistant.ports import AnswerGenerator, EmbeddingModel
from rag_assistant.qdrant import create_qdrant_client
from rag_assistant.rag import RagService
from rag_assistant.vector_store import QdrantVectorStore


@lru_cache
def get_embedding_model() -> EmbeddingModel:
    """Return cached embedding model."""
    settings = get_settings()
    if settings.embedding_provider == "hashing":
        return HashingEmbeddingModel(settings.embedding_dimension)
    return SentenceTransformerEmbeddingModel(settings.embedding_model_name)


@lru_cache
def get_vector_store() -> QdrantVectorStore:
    """Return cached Qdrant vector store."""
    settings = get_settings()
    client = create_qdrant_client(settings)
    return QdrantVectorStore(
        client=client,
        collection_name=settings.qdrant_collection,
        vector_size=settings.embedding_dimension,
    )


@lru_cache
def get_answer_generator() -> AnswerGenerator:
    """Return configured answer generator."""
    settings = get_settings()
    if settings.openai_api_key:
        return OpenAIAnswerGenerator(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            max_context_chars=settings.max_context_chars,
        )
    return ExtractiveAnswerGenerator()


def get_ingestion_service() -> DocumentIngestionService:
    """Return document ingestion service."""
    settings = get_settings()
    return DocumentIngestionService(
        embedding_model=get_embedding_model(),
        vector_store=get_vector_store(),
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )


def get_rag_service() -> RagService:
    """Return RAG service."""
    return RagService(
        embedding_model=get_embedding_model(),
        vector_store=get_vector_store(),
        answer_generator=get_answer_generator(),
    )


def get_app_settings() -> Settings:
    """Return app settings for FastAPI dependency injection."""
    return get_settings()
