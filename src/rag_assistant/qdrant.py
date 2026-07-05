from qdrant_client import QdrantClient

from rag_assistant.config import Settings


def create_qdrant_client(settings: Settings) -> QdrantClient:
    """Create a Qdrant client for remote or local embedded storage.

    Args:
        settings: Application settings.

    Returns:
        Configured Qdrant client.
    """
    if settings.qdrant_url:
        return QdrantClient(url=settings.qdrant_url)

    if settings.qdrant_path is None:
        raise ValueError("Either QDRANT_URL or QDRANT_PATH must be configured")

    settings.qdrant_path.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(settings.qdrant_path))
