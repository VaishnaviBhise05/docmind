"""Vector storage (ChromaDB) + answer generation (Claude)."""
import os
from collections import Counter
from pathlib import Path

import anthropic
import chromadb

from ingest import chunk_text, extract_pages

DATA_DIR = Path(os.getenv("CHROMA_DIR", Path(__file__).parent / "chroma_data"))
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
TOP_K = 5

_db = chromadb.PersistentClient(path=str(DATA_DIR))
_collection = _db.get_or_create_collection("docs")
_client = None

SYSTEM_PROMPT = (
    "You answer questions about the user's documents. "
    "Use ONLY the numbered context passages provided. "
    "Cite the passages you used like [1] or [2][3] right after the claim. "
    "If the answer is not in the passages, say you could not find it in the uploaded documents. "
    "Be concise and direct."
)


def _claude() -> anthropic.Anthropic:
    global _client
    if _client is None:
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY is missing. Add it to your .env file.")
        _client = anthropic.Anthropic()
    return _client


def add_document(filename: str, data: bytes) -> int:
    pages = extract_pages(filename, data)
    if not pages:
        raise ValueError("No readable text found. Scanned PDFs need OCR first.")
    delete_document(filename)  # re-uploading replaces the old version

    docs, ids, metas = [], [], []
    for page, text in pages:
        for chunk in chunk_text(text):
            ids.append(f"{filename}::{len(ids)}")
            docs.append(chunk)
            metas.append({"source": filename, "page": page})
    for i in range(0, len(docs), 100):  # add in batches
        _collection.add(documents=docs[i:i+100], ids=ids[i:i+100], metadatas=metas[i:i+100])
    return len(docs)


def list_documents() -> list[dict]:
    metas = _collection.get(include=["metadatas"])["metadatas"] or []
    counts = Counter(m["source"] for m in metas)
    return [{"name": n, "chunks": c} for n, c in sorted(counts.items())]


def delete_document(filename: str) -> None:
    _collection.delete(where={"source": filename})


def answer(question: str, only_file: str | None = None) -> dict:
    total = _collection.count()
    if total == 0:
        return {"answer": "Upload a document first, then ask me about it.", "sources": []}

    kwargs = {"query_texts": [question], "n_results": min(TOP_K, total)}
    if only_file:
        kwargs["where"] = {"source": only_file}
    res = _collection.query(**kwargs)

    sources = [
        {"id": i + 1, "file": m["source"], "page": m["page"], "text": d}
        for i, (d, m) in enumerate(zip(res["documents"][0], res["metadatas"][0]))
    ]
    context = "\n\n".join(f"[{s['id']}] ({s['file']}, p.{s['page']})\n{s['text']}" for s in sources)

    reply = _claude().messages.create(
        model=MODEL,
        max_tokens=900,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
    )
    return {"answer": reply.content[0].text, "sources": sources}
