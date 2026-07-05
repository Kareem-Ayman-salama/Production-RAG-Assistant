from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Production RAG Assistant"
    environment: str = "local"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    qdrant_url: str = ""
    qdrant_path: Path | None = Path("data/qdrant_local")
    qdrant_collection: str = "production_rag_docs"

    embedding_provider: str = "sentence_transformers"
    embedding_model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    embedding_dimension: int = 384

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    chunk_size: int = Field(default=900, gt=100)
    chunk_overlap: int = Field(default=150, ge=0)
    top_k: int = Field(default=5, gt=0)
    max_context_chars: int = Field(default=6000, gt=1000)

    upload_dir: Path = Path("data/uploads")
    streamlit_api_url: str = "http://localhost:8000"


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
