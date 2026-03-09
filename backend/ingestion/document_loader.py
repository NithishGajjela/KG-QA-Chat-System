import pdfplumber
from fastapi import UploadFile
from config import CHUNK_SIZE


def load_document(file: UploadFile) -> str:
    """
    Extract text content from an uploaded file.
    Supports PDF and plain text files.
    """
    if file.filename and file.filename.lower().endswith(".pdf"):
        text = ""
        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()

    # Plain text files (.txt, .md, etc.)
    raw = file.file.read()
    return raw.decode("utf-8").strip()


def chunk_text(text: str, chunk_size: int = None, overlap: int = 100) -> list[str]:
    """
    Split text into overlapping chunks for LLM processing.
    Uses CHUNK_SIZE from config by default (700 chars).
    """
    if chunk_size is None:
        chunk_size = CHUNK_SIZE

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap

    return chunks
