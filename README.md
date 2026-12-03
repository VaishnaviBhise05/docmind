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


## Project structure

```
docmind/
├── .github/
│   └── workflows/
│       └── ci.yml             # automatic checks on every push
├── backend/
│   ├── main.py                # FastAPI routes and error handling
│   ├── ingest.py              # text extraction and chunking
│   ├── rag.py                 # ChromaDB storage, retrieval, Claude answers
│   └── requirements.txt
├── docs/                      # NEW: screenshots 
│   ├── 01-empty.png
│   ├── 02-answer.png
│   ├── 03-answer-dark.png
│   └── 04-mobile.png
├── frontend/
│   └── index.html             # the web interface
├── .env.example               # placeholder only, no real key
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── LICENSE                    # NEW: MIT license (optional)
├── README.md                  # updated version
├── run.bat                    # Windows start script
└── run.sh                     # Mac / Linux start script
```

## Roadmap

- [ ] Chat history and follow-up questions
- [ ] Streaming answers
- [ ] OCR for scanned PDFs
- [ ] Support for DOCX and web pages
- [ ] User accounts with private document libraries
- [ ] Automated tests for retrieval quality


