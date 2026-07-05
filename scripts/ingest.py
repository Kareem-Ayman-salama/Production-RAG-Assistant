import argparse
from pathlib import Path

from rag_assistant.config import get_settings
from rag_assistant.embeddings import HashingEmbeddingModel, SentenceTransformerEmbeddingModel
from rag_assistant.ingestion import DocumentIngestionService
from rag_assistant.qdrant import create_qdrant_client
from rag_assistant.vector_store import QdrantVectorStore


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Ingest documents into Qdrant.")
    parser.add_argument("paths", nargs="+", type=Path, help="Document paths to ingest.")
    return parser.parse_args()


def main() -> None:
    """Run document ingestion from the command line."""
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
    ingestion_service = DocumentIngestionService(
        embedding_model=embedding_model,
        vector_store=vector_store,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    indexed_chunks = ingestion_service.ingest_paths(args.paths)
    print(f"Indexed {indexed_chunks} chunks.")


if __name__ == "__main__":
    main()
