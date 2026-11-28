#!/usr/bin/env bash
set -e
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Open .env, paste your ANTHROPIC_API_KEY, then run ./run.sh again."
  exit 0
fi
cd backend
uvicorn main:app --reload
