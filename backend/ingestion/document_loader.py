import pdfplumber
from fastapi import UploadFile
from config import CHUNK_SIZE


def load_document(file: UploadFile) -> str:
    """
    Extract text content from an uploaded file.
    Supports PDF, DOCX, and plain text files.
    Images in DOCX are automatically skipped.
    """
    filename = file.filename.lower() if file.filename else ""

    # PDF files
    if filename.endswith(".pdf"):
        text = ""
        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()

    # DOCX files
    if filename.endswith(".docx") or filename.endswith(".doc"):
        try:
            from docx import Document
            import io
            raw = file.file.read()
            doc = Document(io.BytesIO(raw))
            text = ""
            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text.strip() + "\n"
            # Also extract text from tables if any
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text += cell.text.strip() + "\n"
            return text.strip()
        except ImportError:
            raise ValueError(
                "python-docx is not installed. "
                "Run: pip install python-docx"
            )
        except Exception as e:
            raise ValueError(f"Failed to read DOCX file: {str(e)}")

    # Plain text files (.txt, .md, etc.)
    raw = file.file.read()
    try:
        return raw.decode("utf-8").strip()
    except UnicodeDecodeError:
        return raw.decode("latin-1").strip()


def chunk_text(text: str, chunk_size: int = None, overlap: int = 100) -> list[str]:
    """
    Split text into overlapping chunks for LLM processing.
    Uses CHUNK_SIZE from config by default (700 chars).
    Chunks are split at sentence boundaries where possible
    to avoid cutting facts in half.
    """
    if chunk_size is None:
        chunk_size = CHUNK_SIZE

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        # Try to split at a sentence boundary (. or \n)
        # so facts don't get cut in half
        if end < len(text):
            # Look for nearest sentence end within last 150 chars of chunk
            split_at = end
            for i in range(end, max(start + chunk_size - 150, start), -1):
                if text[i] in (".", "\n"):
                    split_at = i + 1
                    break
            end = split_at

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = end - overlap

    return chunks