# Multi-Agent Medical Diagnosis MVP

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688.svg)
![React](https://img.shields.io/badge/frontend-React-61DAFB.svg)

A scaled-down, runnable version of a multi-agent AI medical diagnosis decision-support system.
Specialist agents (Cardiology, Radiology, Pathology, Neurology, General) analyze a patient case
in parallel via LangGraph, streaming their findings to the UI as they complete. A RAG layer
retrieves supporting guideline evidence from a small local knowledge base, a Diagnosis agent
synthesizes the findings, a Treatment agent recommends next steps, a drug-interaction/allergy
check cross-references the proposed treatment against the patient's medications, and a
rule-based safety layer flags low-confidence or under-documented cases for additional testing
rather than guessing. A doctor can approve, reject, or edit the diagnosis, and past cases are
kept in a history list. There is no autonomous action — this is a clinical decision-support tool
for a human doctor to review.

## What's scoped down for the MVP (vs. the full production spec)

- **LLM**: Groq's free API (OpenAI-compatible), not a paid provider.
- **RAG**: local FAISS + local `sentence-transformers` embeddings over a handful of hand-written
  seed guideline docs (`data/knowledge_base/`) and drug-interaction notes
  (`data/interactions/`), not a real medical literature corpus or interaction database.
- **Radiology agent**: an image can optionally be attached and is analyzed by a Groq vision
  model; without one it falls back to reasoning over a text description only. Not a
  clinical-grade imaging model.
- **Storage**: in-memory (resets on restart) — not Postgres/Redis, so case history is lost when
  the backend restarts.
- **Safety layer**: confidence-threshold + missing-data checks, plus a separate LLM-based
  medication/allergy interaction check — not a validated drug interaction database.

## Setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# edit .env and set GROQ_API_KEY to a free key from https://console.groq.com
```

```powershell
cd frontend
npm install
Copy-Item .env.example .env
```

## Run

Backend:

```powershell
uvicorn app.main:app --reload --port 8000
```

Swagger UI (for testing the API directly): http://127.0.0.1:8000/docs

Frontend:

```powershell
cd frontend
npm run dev
```

Open http://localhost:5173

## Try it

1. In the UI, click "Load sample" for the STEMI or pneumonia case, then "Submit case" — specialist
   findings stream in one at a time, followed by the diagnosis, treatment plan, and safety check.
2. Add medications/allergies (e.g. `warfarin` as a medication and `aspirin` as an allergy on the
   STEMI case) to see the drug-interaction warning banner.
3. Click "Edit diagnosis" to revise the condition/reasoning before approving, or use
   Approve/Reject directly.
4. Check the case history rail to revisit past cases.
5. Equivalently, via `/docs`: `POST /cases` with the contents of
   `sample_requests/chest_pain_stemi_case.json`, then `GET /cases/{case_id}`,
   `GET /cases`, and `POST /cases/{case_id}/decision`. Trimming fields from either sample flips
   `safety.flagged` to `true` (confidence below the 70% threshold, or too much missing data).

## Known limitations / future work

- Groq/Llama JSON output can occasionally fail schema validation even in JSON mode; `app/llm.py`
  retries with error feedback but doesn't guarantee success.
- Groq model names are periodically deprecated — `GROQ_MODEL`/`GROQ_VISION_MODEL` in `.env` are
  the only places the models are named, so swapping models needs no code change.
- In-memory case store loses all data on restart; a real deployment would use Postgres for
  persistence and Redis for shared state across workers.
- The drug-interaction check is LLM-based over a small seed reference doc, not a validated
  clinical interaction database — treat its warnings as a prompt to double-check, not a
  guarantee of safety (or of catching everything).
- Groq's free tier has a daily token limit; heavy use (many cases, each running 8 LLM calls) can
  hit `429 rate_limit_exceeded` — the streaming endpoint surfaces this as a visible error rather
  than hanging, but there's no backoff/retry/queueing.
