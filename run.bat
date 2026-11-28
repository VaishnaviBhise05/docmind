@echo off
if not exist .venv ( python -m venv .venv )
call .venv\Scripts\activate
pip install -r backend\requirements.txt
if not exist .env ( copy .env.example .env & echo Open .env, paste your ANTHROPIC_API_KEY, then run run.bat again. & pause & exit /b )
cd backend
start http://127.0.0.1:8000
uvicorn main:app --reload
