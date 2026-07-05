from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    app_name: str


class IngestResponse(BaseModel):
    """Document ingestion response."""

    indexed_chunks: int
    filenames: list[str]


class ChatRequest(BaseModel):
    """Chat request payload."""

    question: str = Field(min_length=1)
    top_k: int | None = Field(default=None, gt=0, le=20)


class CitationResponse(BaseModel):
    """Citation returned to the client."""

    source_name: str
    page_number: int | None
    score: float


class RetrievedChunkResponse(BaseModel):
    """Retrieved context preview."""

    source_name: str
    page_number: int | None
    score: float
    text: str


class ChatResponse(BaseModel):
    """Chat response payload."""

    answer: str
    citations: list[CitationResponse]
    retrieved_chunks: list[RetrievedChunkResponse]
