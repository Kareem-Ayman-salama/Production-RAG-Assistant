# Production RAG Assistant with FastAPI, Qdrant, and LLM Evaluation

Production-ready RAG chatbot for real PDF and DOCX files. The project includes
document ingestion, chunking, embeddings, Qdrant vector search, source citations,
a FastAPI backend, Streamlit UI, Docker support, tests, and a lightweight
retrieval/answer evaluation workflow.

## Features

- PDF and DOCX ingestion with page/section metadata.
- Configurable overlapping chunking strategy.
- Multilingual Sentence Transformers embeddings for Arabic and English.
- Qdrant vector database.
- RAG answers with citations to source files and pages.
- FastAPI endpoints for upload, ingestion, chat, and health checks.
- Streamlit chat UI.
- Docker Compose for API, UI, and Qdrant.
- Unit tests for chunking, retrieval orchestration, and evaluation metrics.
- Simple JSONL-based evaluation for retrieval hit rate and answer grounding.

## Architecture

```text
data layer       loaders, embeddings, Qdrant repository
domain logic     chunking, ingestion, retrieval, answer generation, evaluation
presentation     FastAPI backend and Streamlit UI
```

## Quick Start

1. Create your environment file:

```powershell
Copy-Item .env.example .env
```

2. Add your OpenAI key in `.env` if you want generated answers. Without it, the
   assistant returns grounded extractive answers from retrieved chunks.

3. Run locally without Docker:

```powershell
uvicorn rag_assistant.api.main:app --reload
streamlit run streamlit_app.py
```

4. Or run with Docker:

```powershell
docker compose up --build
```

5. Open:

- API docs: `http://localhost:8000/docs`
- Streamlit UI: `http://localhost:8501`
- Qdrant dashboard: `http://localhost:6333/dashboard`

## Local Development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
uvicorn rag_assistant.api.main:app --reload
```

In a second terminal:

```powershell
streamlit run streamlit_app.py
```

## API Usage

Upload and ingest files:

```powershell
curl.exe -F "files=@data/docs/example.pdf" http://localhost:8000/documents/ingest
```

Ask a question:

```powershell
curl.exe -X POST http://localhost:8000/chat `
  -H "Content-Type: application/json" `
  -d "{\"question\":\"What is this document about?\",\"top_k\":5}"
```

## Evaluation

Create `eval/questions.jsonl`:

```jsonl
{"question":"What is the refund policy?","expected_sources":["policy.pdf"]}
{"question":"Who owns the approval process?","expected_sources":["handbook.docx"]}
```

Run:

```powershell
python scripts/evaluate.py --dataset eval/questions.jsonl
```

## CV Description

**Production RAG Assistant with FastAPI, Qdrant, and LLM Evaluation**

Built a production-style Retrieval-Augmented Generation assistant for PDF/DOCX
knowledge bases using FastAPI, Qdrant, Sentence Transformers embeddings, and a
Streamlit interface. Implemented document ingestion, chunking, source citations,
Docker deployment, automated tests, and lightweight retrieval/answer evaluation.
