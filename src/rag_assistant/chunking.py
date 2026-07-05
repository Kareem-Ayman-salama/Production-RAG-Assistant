import hashlib
import re
import uuid

from rag_assistant.domain import DocumentChunk, DocumentPage


WHITESPACE_PATTERN = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Normalize text whitespace for embedding and retrieval.

    Args:
        text: Raw extracted text.

    Returns:
        Text with compact whitespace.
    """
    return WHITESPACE_PATTERN.sub(" ", text).strip()


def chunk_pages(
    pages: list[DocumentPage],
    chunk_size: int,
    chunk_overlap: int,
) -> list[DocumentChunk]:
    """Split document pages into overlapping character chunks.

    Args:
        pages: Extracted pages or sections.
        chunk_size: Maximum chunk size in characters.
        chunk_overlap: Overlap between neighboring chunks.

    Returns:
        Document chunks with source metadata.

    Raises:
        ValueError: If chunk settings are invalid.
    """
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    chunks: list[DocumentChunk] = []
    for page in pages:
        text = normalize_text(page.text)
        if not text:
            continue

        start = 0
        local_index = 0
        step = chunk_size - chunk_overlap
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        chunk_id=_build_chunk_id(
                            page.source_name,
                            page.page_number,
                            local_index,
                            chunk_text,
                        ),
                        text=chunk_text,
                        source_name=page.source_name,
                        source_path=str(page.source_path),
                        page_number=page.page_number,
                        chunk_index=local_index,
                    )
                )
            if end == len(text):
                break
            start += step
            local_index += 1
    return chunks


def _build_chunk_id(
    source_name: str,
    page_number: int | None,
    chunk_index: int,
    text: str,
) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    page_label = "doc" if page_number is None else str(page_number)
    stable_key = f"{source_name}:{page_label}:{chunk_index}:{digest}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, stable_key))
