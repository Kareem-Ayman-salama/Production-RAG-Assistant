from pathlib import Path

from docx import Document
from pypdf import PdfReader

from rag_assistant.domain import DocumentPage


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def validate_document_path(path: Path) -> None:
    """Validate that a document path exists and has a supported extension.

    Args:
        path: Path to validate.

    Raises:
        FileNotFoundError: If the path does not exist.
        ValueError: If the extension is unsupported.
    """
    if not path.exists():
        raise FileNotFoundError(f"Document does not exist: {path}")
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported document type: {path.suffix}")


def load_document(path: Path) -> list[DocumentPage]:
    """Load a PDF, DOCX, TXT, or Markdown document into pages/sections.

    Args:
        path: Document path.

    Returns:
        Extracted document pages or sections.
    """
    validate_document_path(path)
    extension = path.suffix.lower()
    if extension == ".pdf":
        return _load_pdf(path)
    if extension == ".docx":
        return _load_docx(path)
    return _load_text(path)


def _load_pdf(path: Path) -> list[DocumentPage]:
    reader = PdfReader(str(path))
    pages: list[DocumentPage] = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(
                DocumentPage(
                    source_path=path,
                    source_name=path.name,
                    text=text,
                    page_number=index,
                )
            )
    return pages


def _load_docx(path: Path) -> list[DocumentPage]:
    document = Document(str(path))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    text = "\n".join(paragraphs).strip()
    if not text:
        return []
    return [
        DocumentPage(
            source_path=path,
            source_name=path.name,
            text=text,
            page_number=None,
        )
    ]


def _load_text(path: Path) -> list[DocumentPage]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    return [
        DocumentPage(
            source_path=path,
            source_name=path.name,
            text=text,
            page_number=None,
        )
    ]
