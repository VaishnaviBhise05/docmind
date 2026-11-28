# DocMind: chat with your documents

Upload a PDF, TXT or Markdown file and ask questions in plain language. DocMind finds the most relevant passages and has Claude answer from them, with numbered citations you can click to see the original text.

**How it works (RAG):** file → split into chunks → stored in ChromaDB as embeddings → your question retrieves the top 5 chunks → Claude answers using only those chunks.

## Quick start (VS Code)

1. Open this folder in VS Code (`File > Open Folder`).
2. Open the terminal (`Ctrl + ~`).
3. Run the start script:
   - **Windows:** `run.bat`
   - **Mac / Linux:** `./run.sh`
4. The first run creates `.env`. Open it, paste your key from <https://console.anthropic.com>, and run the script again.
5. Open <http://127.0.0.1:8000>.

The first upload downloads a small embedding model (about 80 MB), so it takes a minute. After that it is fast.

### Manual setup
```bash
python -m venv .venv
.venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env          # then add your key
cd backend
uvicorn main:app --reload
```

### Docker
```bash
docker compose up --build
```

## API
| Method | Route | Purpose |
|---|---|---|
| POST | `/api/upload` | Upload a file |
| GET | `/api/docs` | List uploaded documents |
| DELETE | `/api/docs/{name}` | Remove a document |
| POST | `/api/ask` | `{ "query": "...", "file": "optional.pdf" }` |

Interactive docs: <http://127.0.0.1:8000/docs>

## Project layout
```
backend/   FastAPI app, chunking (ingest.py), retrieval + Claude (rag.py)
frontend/  Single-page UI
```

## Ideas to extend
- Chat history and follow-up questions
- OCR for scanned PDFs
- Login and per-user document libraries
- Streaming answers

## Requirements
Python 3.9+ and an Anthropic API key.
