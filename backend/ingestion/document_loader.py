import re
import io
import pdfplumber
from fastapi import UploadFile
from config import CHUNK_SIZE


# -----------------------------
# TEXT CLEANING
# -----------------------------
def clean_extracted_text(text: str) -> str:
    """
    Clean raw extracted text from PDFs/DOCX/TXT before chunking.

    Features:
    - Converts bullet symbols to standard "-"
    - Preserves headings and numbered lists
    - Removes page numbers
    - Normalizes whitespace
    """

    # Replace bullet symbols with "-"
    text = re.sub(r"^\s*[~•➢◦▪▸►●]\s*", "- ", text, flags=re.MULTILINE)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove standalone page numbers
    text = re.sub(r"^\s*\d{1,3}\s*$", "", text, flags=re.MULTILINE)

    # Normalize spacing inside lines
    lines = []
    for line in text.split("\n"):
        lines.append(" ".join(line.split()))

    return "\n".join(lines).strip()


# -----------------------------
# PDF LOADER (STREAM SAFE)
# -----------------------------
def load_pdf(file: UploadFile) -> str:
    """
    Extract text from PDF.

    Note:
    - pdfplumber loads page-by-page → already memory efficient
    - Safe for large files (10–50MB typical)
    """
    text = ""

    with pdfplumber.open(file.file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    return clean_extracted_text(text)


# -----------------------------
# DOCX LOADER
# -----------------------------
def load_docx(file: UploadFile) -> str:
    """
    Extract text from DOCX files.

    - Skips images automatically
    - Includes tables
    """
    try:
        from docx import Document

        raw = file.file.read()
        doc = Document(io.BytesIO(raw))

        text = ""

        # Paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text.strip() + "\n"

        # Tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text.strip() + "\n"

        return clean_extracted_text(text)

    except ImportError:
        raise ValueError("python-docx not installed. Run: pip install python-docx")
    except Exception as e:
        raise ValueError(f"Failed to read DOCX file: {str(e)}")


# -----------------------------
# TXT STREAMING LOADER (KEY FEATURE)
# -----------------------------
def load_txt_streaming(file: UploadFile, chunk_bytes: int = 500_000):
    """
    Stream large text files instead of loading entirely into memory.

    Why this matters:
    - Prevents memory crash for 20MB+ files
    - Enables real-time ingestion pipelines
    - Works well with chunk_text()

    Yields:
        Cleaned text chunks
    """
    while True:
        chunk = file.file.read(chunk_bytes)

        if not chunk:
            break

        try:
            text = chunk.decode("utf-8")
        except UnicodeDecodeError:
            text = chunk.decode("latin-1")

        yield clean_extracted_text(text)


# -----------------------------
# MAIN DOCUMENT LOADER
# -----------------------------
def load_document(file: UploadFile):
    """
    Entry point for document ingestion.

    Supports:
    - PDF
    - DOCX / DOC
    - TXT / MD (streamed)

    Returns:
    - Full text (PDF/DOCX)
    - Generator (TXT streaming)
    """
    filename = file.filename.lower() if file.filename else ""

    # PDF
    if filename.endswith(".pdf"):
        return load_pdf(file)

    # DOCX
    if filename.endswith(".docx") or filename.endswith(".doc"):
        return load_docx(file)

    # TEXT FILES (STREAMING MODE)
    return load_txt_streaming(file)


# -----------------------------
# TEXT CHUNKING
# -----------------------------
def chunk_text(text: str, chunk_size: int = None, overlap: int = 100) -> list[str]:
    """
    Split text into overlapping chunks for LLM processing.

    Features:
    - Uses sentence-aware splitting
    - Prevents breaking meaning mid-sentence
    - Adds overlap for context continuity

    Args:
        text: input text
        chunk_size: max characters per chunk
        overlap: overlapping characters between chunks

    Returns:
        List of text chunks
    """

    if chunk_size is None:
        chunk_size = CHUNK_SIZE

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size

        # Try to split at sentence boundary
        if end < text_length:
            split_at = end

            for i in range(end, max(start + chunk_size - 150, start), -1):
                if text[i] in (".", "\n"):
                    split_at = i + 1
                    break

            end = split_at

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # Move forward with overlap
        start = max(end - overlap, 0)

    return chunks