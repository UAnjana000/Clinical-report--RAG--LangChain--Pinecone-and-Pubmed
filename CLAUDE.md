# DeepCare — Claude Code Guide

## What this project is
AI-powered clinical decision support for lab reports. Ingests PDF/image blood-work, OCRs it, flags abnormalities, generates follow-up questionnaires, ranks candidate diseases, and produces cost + burden estimates. **Not a medical diagnosis.**

## Repo structure
```
backend/        FastAPI API (Python 3.11+)
  app/
    ai/graph/   LangGraph 11-node pipeline (build.py → nodes.py)
    ai/logic/   PURE PYTHON deterministic logic (abnormality, ranking, cost, burden, trend)
    ai/rag/     Ollama embeddings → Pinecone retrieval
    api/routers/ REST endpoints
    seed/       Reference data (run: python -m app.seed)
  samsung.env         local secrets (gitignored)
  samsung.env.example committed template with empty keys
  requirements.txt

frontend/       Vite + React + TypeScript
  src/
    services/   Axios API clients (client.ts has 401 refresh interceptor)
    context/    AuthContext — token lifecycle
    pages/      Login, Register, Dashboard, Upload, Analysis, History, Settings
```

## Hard constraints — never break these
1. **No paid LLM/embedding APIs.** LLM = local Ollama `llama3.1:8b`. Embeddings = `nomic-embed-text` (768-dim). Never add `openai`, `anthropic`, or any paid SDK to imports or requirements.txt.
2. **samsung.env only** (not `.env`). Config is loaded via `pydantic-settings` with an absolute path in `config.py`. Never change the env file name or switch to `.env`.
3. **Deterministic medical logic is pure Python.** The files `ai/logic/abnormality.py`, `ranking.py`, `cost.py`, `burden.py`, `trend.py` must never contain LLM calls. Disease probabilities are computed in Python; the LLM only writes prose rationale text.
4. **Pinecone index dimension = 768.** Configured in `config.py:EMBED_DIM`. Never change it without also changing the embedding model.
5. **Disclaimer always present.** Every `/api/analysis` response includes a `disclaimer` field (`build.py:86`). The UI renders it via `<Disclaimer>` in `Analysis.tsx`.

## Key invariants
- `nodes.py:compute_cost` must NOT call `cost.price_tests()` — it reads from `recommended_tests` state (already priced by `recommend_tests` node).
- `nodes.py:match_diseases` calls `_load_reported_symptoms()` to load any previously submitted questionnaire answers. Symptom keywords live in `AnalysisNodes._SYMPTOM_KEYWORDS`.
- `analysis.py` endpoint is `async` and wraps `run_analysis` in `asyncio.to_thread()` — keep it that way.
- `setClientTokens` in `client.ts` persists to `sessionStorage` — session survives page refresh.
- `forgot_password` in `auth.py` catches `EmailNotConfiguredError` silently (logs a warning, returns generic 200).
- `main.py:lifespan` validates `JWT_SECRET` is non-empty at startup.
- `config.py` uses `Path(__file__).parent.parent / "samsung.env"` (absolute path) so uvicorn launch directory doesn't matter.

## Dev setup (backend)
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy samsung.env.example samsung.env
# edit samsung.env: set JWT_SECRET to a random string
python -m app.seed
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Check `/health` — it returns `seed_warning` if the DB is empty.

## Dev setup (frontend)
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

## External prerequisites (cannot be pip-installed)
| Prerequisite | Purpose | Graceful degradation |
|---|---|---|
| Tesseract OS binary | Image OCR (JPG/PNG uploads) | PDF uploads still work |
| `ollama serve` + models | LLM prose + embeddings | Falls back to template text |
| `ollama pull llama3.1:8b` | Chat model | Template fallback |
| `ollama pull nomic-embed-text` | 768-dim embeddings | RAG returns empty |
| Pinecone API key | RAG citations | Analysis completes without citations |
| SMTP credentials | Password reset emails | Endpoint returns generic 200, logs warning |

## Seed data (reference spec → `clinical_reference_spec.md`)
The `python -m app.seed` command is idempotent (ON CONFLICT DO NOTHING). It seeds:
- **ReferenceRanges** — 38 analytes across CBC, lipids, HbA1c, thyroid, LFT, KFT, iron/B12
- **Diseases** — 9 conditions with markers, symptoms, specialist, recommended tests
- **TestCatalog** — 10 tests with INR costs and turnaround times

Full values documented in `clinical_reference_spec.md`.

## Testing approach
No automated test suite. Verify via:
1. `GET /health` — confirms startup + seeding
2. Register → login → upload a PDF → run analysis → check response has `conditions`, `disclaimer`, `cost`, `burden`
3. Submit questionnaire answers → re-run analysis → verify `symptom_match` > 0 in `ranked` conditions
