"""Turn uploaded files into small overlapping text chunks."""
from io import BytesIO

from pypdf import PdfReader

CHUNK_SIZE = 900      # characters per chunk
CHUNK_OVERLAP = 150   # characters shared between neighbouring chunks


def extract_pages(filename: str, data: bytes) -> list[tuple[int, str]]:
    """Return [(page_number, text), ...] for a PDF, TXT or MD file."""
    name = filename.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        pages = [(i + 1, (p.extract_text() or "").strip()) for i, p in enumerate(reader.pages)]
    elif name.endswith((".txt", ".md")):
        pages = [(1, data.decode("utf-8", errors="replace").strip())]
    else:
        raise ValueError("Unsupported file type. Please upload a PDF, TXT or MD file.")
    return [(n, t) for n, t in pages if t]


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    text = " ".join(text.split())
    if len(text) <= size:
        return [text] if text else []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        # try to end on a sentence boundary so chunks read naturally
        if end < len(text):
            cut = text.rfind(". ", start + size // 2, end)
            if cut != -1:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
