from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile

from rag_assistant.api.dependencies import (
    get_app_settings,
    get_ingestion_service,
    get_rag_service,
)
from rag_assistant.api.schemas import (
    ChatRequest,
    ChatResponse,
    CitationResponse,
    HealthResponse,
    IngestResponse,
    RetrievedChunkResponse,
)
from rag_assistant.config import Settings
from rag_assistant.ingestion import DocumentIngestionService
from rag_assistant.loaders import SUPPORTED_EXTENSIONS
from rag_assistant.rag import RagService

app = FastAPI(
    title="Production RAG Assistant",
    version="0.1.0",
)


@app.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_app_settings)) -> HealthResponse:
    """Return service health."""
    return HealthResponse(status="ok", app_name=settings.app_name)


@app.post("/documents/ingest", response_model=IngestResponse)
async def ingest_documents(
    files: list[UploadFile] = File(...),
    settings: Settings = Depends(get_app_settings),
    ingestion_service: DocumentIngestionService = Depends(get_ingestion_service),
) -> IngestResponse:
    """Upload and ingest PDF, DOCX, TXT, or Markdown documents."""
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: list[Path] = []

    for file in files:
        filename = Path(file.filename or "").name
        suffix = Path(filename).suffix.lower()
        if suffix not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type for {filename}",
            )

        target_path = settings.upload_dir / filename
        content = await file.read()
        target_path.write_bytes(content)
        saved_paths.append(target_path)

    indexed_chunks = ingestion_service.ingest_paths(saved_paths)
    return IngestResponse(
        indexed_chunks=indexed_chunks,
        filenames=[path.name for path in saved_paths],
    )


@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    settings: Settings = Depends(get_app_settings),
    rag_service: RagService = Depends(get_rag_service),
) -> ChatResponse:
    """Answer a question using indexed documents."""
    top_k = request.top_k or settings.top_k
    try:
        result = rag_service.answer(question=request.question, top_k=top_k)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ChatResponse(
        answer=result.answer,
        citations=[
            CitationResponse(
                source_name=citation.source_name,
                page_number=citation.page_number,
                score=citation.score,
            )
            for citation in result.citations
        ],
        retrieved_chunks=[
            RetrievedChunkResponse(
                source_name=retrieved.chunk.source_name,
                page_number=retrieved.chunk.page_number,
                score=retrieved.score,
                text=retrieved.chunk.text[:700],
            )
            for retrieved in result.retrieved_chunks
        ],
    )
