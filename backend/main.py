"""DocMind API. Run with:  uvicorn main:app --reload"""
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")  # must run before importing rag

import anthropic  # noqa: E402
from fastapi import FastAPI, File, HTTPException, UploadFile  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from pydantic import BaseModel  # noqa: E402

import rag  # noqa: E402

FRONTEND = Path(__file__).parent.parent / "frontend"
MAX_UPLOAD_MB = 20

app = FastAPI(title="DocMind")


class Question(BaseModel):
    query: str
    file: str | None = None


@app.get("/")
def home():
    return FileResponse(FRONTEND / "index.html")


@app.get("/api/docs")
def docs():
    return rag.list_documents()


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"File is larger than {MAX_UPLOAD_MB} MB.")
    try:
        chunks = rag.add_document(file.filename, data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(400, f"Could not read this file: {e}")
    return {"name": file.filename, "chunks": chunks}


@app.delete("/api/docs/{name}")
def remove(name: str):
    rag.delete_document(name)
    return {"deleted": name}


@app.post("/api/ask")
def ask(q: Question):
    if not q.query.strip():
        raise HTTPException(400, "Type a question first.")
    try:
        return rag.answer(q.query.strip(), q.file)
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except anthropic.AuthenticationError:
        raise HTTPException(401, "Your Anthropic API key was rejected. Check the key in .env.")
    except anthropic.APIError as e:
        raise HTTPException(502, f"Claude API error: {e}")
