# Multi-Agent Medical Diagnosis MVP

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688.svg)
![React](https://img.shields.io/badge/frontend-React-61DAFB.svg)

A scaled-down, runnable version of a multi-agent AI medical diagnosis decision-support system.
Specialist agents (Cardiology, Radiology, Pathology, Neurology, General) analyze a patient case
in parallel via LangGraph, a RAG layer retrieves supporting guideline evidence from a small local
knowledge base, a Diagnosis agent synthesizes the findings, a Treatment agent recommends next
steps, and a rule-based safety layer flags low-confidence or under-documented cases for
additional testing rather than guessing. There is no autonomous action — this is a clinical
decision-support tool for a human doctor to review.

## What's scoped down for the MVP (vs. the full production spec)

- **LLM**: Groq's free API (OpenAI-compatible), not a paid provider.
- **RAG**: local FAISS + local `sentence-transformers` embeddings over ~4 hand-written seed
  guideline docs (`data/knowledge_base/`), not a real medical literature corpus.
- **Radiology agent**: reasons over a *text description* of imaging findings, not actual
  image/DICOM files (no vision model/CNN).
- **Frontend**: none — use FastAPI's auto-generated Swagger UI at `/docs`.
- **Storage**: in-memory (resets on restart) — not Postgres/Redis.
- **Safety layer**: confidence-threshold + missing-data checks only — no drug interaction database.

## Setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# edit .env and set GROQ_API_KEY to a free key from https://console.groq.com
```

## Run

```powershell
uvicorn app.main:app --reload --port 8000
```

Open http://127.0.0.1:8000/docs

## Try it

1. Expand `POST /cases`, click "Try it out", paste the contents of
   `sample_requests/chest_pain_stemi_case.json`, and execute.
   Expect 5 specialist findings, a diagnosis around STEMI / acute myocardial infarction, treatment
   steps mentioning reperfusion/aspirin, and `safety.flagged: false`.
2. Copy the returned `case_id` and try `GET /cases/{case_id}`.
3. Try `POST /cases/{case_id}/decision` with `{"decision": "approved"}`.
4. Try `sample_requests/pneumonia_case.json` for a different presentation, and try trimming
   fields out of either sample to see `safety.flagged` flip to `true` (confidence below the
   70% threshold, or too much missing data) — this demonstrates the "recommend additional
   tests instead of guessing" safety behavior.

## Known limitations / future work

- Groq/Llama JSON output can occasionally fail schema validation even in JSON mode; `app/llm.py`
  retries with error feedback but doesn't guarantee success.
- Groq model names are periodically deprecated — `GROQ_MODEL` in `.env` is the only place the
  model is named, so swapping models needs no code change.
- In-memory case store loses all data on restart; a real deployment would use Postgres for
  persistence and Redis for shared state across workers.
- No drug interaction/contraindication database — the treatment agent only cites guideline
  excerpts, it doesn't cross-check against patient allergies or other medications.
