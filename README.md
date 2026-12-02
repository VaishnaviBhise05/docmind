# DocMind

**Chat with your documents.** Upload a PDF, text, or Markdown file, ask questions in plain language, and get answers that cite the exact passages they came from.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-ff6f61)
![Claude](https://img.shields.io/badge/Claude-Anthropic%20API-14213d)
![License](https://img.shields.io/badge/License-MIT-green)

<!-- Add a screenshot or GIF of the app here:
![DocMind screenshot](docs/screenshot.png)
-->

## Why this project

Language models can sound confident while making things up. DocMind uses **Retrieval-Augmented Generation (RAG)** to keep answers grounded: it first finds the relevant passages in *your* files, then asks Claude to answer using only those passages. Every claim carries a numbered citation, and clicking it shows the original text and page, so answers are easy to verify.

## Features

- Upload **PDF, TXT, and MD** files (up to 20 MB each)
- Answers with **clickable citations** that show the source passage and page number
- Ask across **all documents**, or limit the search to **one file**
- **Persistent storage**: uploaded documents are still there after a restart
- Re-uploading a file replaces its old version
- Clear error messages for bad API keys, unsupported files, and empty PDFs
- One-command start scripts for Windows, Mac, and Linux
- Docker support and a GitHub Actions CI check

## How it works

```mermaid
flowchart LR
    A[Upload file] --> B[Extract text per page]
    B --> C[Split into overlapping chunks]
    C --> D[(ChromaDB<br/>embeddings)]
    E[Your question] --> F[Retrieve top 5 chunks]
    D --> F
    F --> G[Claude answers from<br/>those chunks only]
    G --> H[Answer + citations]
```

1. **Ingest:** text is extracted page by page and split into chunks of about 900 characters with 150 characters of overlap, preferring sentence boundaries.
2. **Embed and store:** ChromaDB embeds each chunk locally (all-MiniLM-L6-v2) and saves it with its file name and page.
3. **Retrieve:** your question is embedded and the 5 closest chunks are fetched.
4. **Generate:** Claude receives the numbered chunks and is instructed to answer only from them, cite them as `[1]`, `[2]`, and say so when the answer is not in the documents.

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| Vector database | ChromaDB (local, persistent) |
| LLM | Anthropic Claude API |
| PDF parsing | pypdf |
| Frontend | HTML, CSS, and JavaScript, with no build step |
| DevOps | Docker, Docker Compose, GitHub Actions |

## Getting started

### Prerequisites

- **Python 3.9 or newer**
- An **Anthropic API key** from [console.anthropic.com](https://console.anthropic.com). The account needs a small credit balance.

### Quick start

```bash
git clone https://github.com/VaishnaviBhise05/docmind.git
cd docmind
```

Then run the start script:

| System | Command |
|---|---|
| Windows | `run.bat` |
| Mac / Linux | `./run.sh` |

On the first run the script creates a `.env` file and stops. Open `.env`, paste your key, and run the script again:

```
ANTHROPIC_API_KEY=sk-ant-your-real-key
```

Open **http://127.0.0.1:8000** in your browser.

> The first upload downloads a small embedding model (about 80 MB). This happens once.

### Manual setup

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
copy .env.example .env
cd backend
python -m uvicorn main:app --reload
```

**Mac / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
cd backend
python -m uvicorn main:app --reload
```

Remember to put your real key in `.env` before starting the server.

### Docker

```bash
docker compose up --build
```

The app runs at http://localhost:8000, and your documents are kept in a Docker volume.

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | none | Your Anthropic API key |
| `CLAUDE_MODEL` | No | `claude-sonnet-4-6` | Claude model used for answers |
| `CHROMA_DIR` | No | `backend/chroma_data` | Where the vector database is stored |

> **Never commit your `.env` file.** It is listed in `.gitignore`. Only `.env.example`, which holds a placeholder, belongs in the repository.

## API reference

Interactive docs are available at http://127.0.0.1:8000/docs while the server is running.

| Method | Route | Description |
|---|---|---|
| `GET` | `/api/docs` | List uploaded documents |
| `POST` | `/api/upload` | Upload a file (multipart form, field `file`) |
| `DELETE` | `/api/docs/{name}` | Remove a document |
| `POST` | `/api/ask` | Ask a question |

Example request:

```bash
curl -X POST http://127.0.0.1:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the main conclusions?", "file": "report.pdf"}'
```

`file` is optional. Leave it out to search all documents.

Example response:

```json
{
  "answer": "The report concludes that ... [1][3]",
  "sources": [
    { "id": 1, "file": "report.pdf", "page": 4, "text": "..." }
  ]
}
```

## Project structure

```
docmind/
├── backend/
│   ├── main.py            # FastAPI routes and error handling
│   ├── ingest.py          # Text extraction and chunking
│   ├── rag.py             # ChromaDB storage, retrieval, Claude answers
│   └── requirements.txt
├── frontend/
│   └── index.html         # Single-page interface
├── .github/workflows/
│   └── ci.yml             # Compile and chunking checks
├── .env.example           # Template for your API key
├── Dockerfile
├── docker-compose.yml
├── run.bat                # Windows start script
├── run.sh                 # Mac / Linux start script
└── README.md
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `401 Unauthorized` when asking | The key in `.env` is missing or still says `your-key-here`. Paste a real key and restart the server |
| `502 Bad Gateway` when asking | Usually no credit on the Anthropic account. Check Billing in the console |
| `ERR_CONNECTION_REFUSED` | The server is not running. Start it again and keep the terminal open |
| `No readable text found` | The PDF is a scan. Run OCR on it first |
| `python is not recognized` | Reinstall Python and tick "Add Python to PATH" |
| Port 8000 is busy | Add `--port 8001` to the uvicorn command |
| PowerShell blocks `activate` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |

## Limitations

- Scanned PDFs without selectable text are not supported (no OCR yet).
- There is no login. Everyone using the running instance shares the same documents.
- Each question is answered on its own, with no chat memory yet.

## Roadmap

- [ ] Chat history and follow-up questions
- [ ] Streaming answers
- [ ] OCR for scanned PDFs
- [ ] Support for DOCX and web pages
- [ ] User accounts with private document libraries
- [ ] Automated tests for retrieval quality

## Contributing

Issues and pull requests are welcome. For larger changes, please open an issue first to discuss what you would like to change.

## License

Released under the [MIT License](LICENSE).

## Author

Built by [Vaishnavi Bhise](https://github.com/VaishnaviBhise05).
