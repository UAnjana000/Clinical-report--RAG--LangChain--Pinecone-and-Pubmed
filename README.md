# DeepCare

AI-powered clinical **decision support** for lab reports and vitals — not a medical diagnosis.

DeepCare ingests blood-work reports (PDF/JPG/PNG), extracts values via OCR, flags abnormalities against reference ranges, generates follow-up questionnaires, ranks candidate conditions with a LangGraph pipeline (local Ollama + optional Pinecone RAG), and returns test recommendations with cost and burden estimates.

> **Disclaimer:** This tool provides informational clinical decision support. It is not a medical diagnosis and does not replace evaluation by a qualified clinician. Consult a licensed healthcare professional before making any health decision.

## Repository layout

```
DeepCare-main/
├── backend/          # FastAPI API, SQLAlchemy models, AI/RAG pipeline
│   ├── app/
│   │   ├── api/      # REST routers (auth, reports, analysis, …)
│   │   ├── ai/       # Ollama, Pinecone, LangGraph, deterministic logic
│   │   ├── core/     # JWT security, SMTP email
│   │   ├── models/   # SQLAlchemy ORM
│   │   ├── schemas/  # Pydantic v2 request/response
│   │   ├── seed/     # Reference ranges, disease KG, test catalog
│   │   └── services/ # OCR, medical parser, trends
│   ├── samsung.env.example
│   └── README.md     # Detailed backend setup
├── frontend/         # Vite + React + TS dashboard (Prompt 4)
│   ├── src/
│   │   ├── pages/    # Login, Register, Dashboard, Upload, Analysis, History, Settings
│   │   ├── components/
│   │   ├── services/ # Axios + React Query hooks
│   │   └── hooks/
│   └── .env.example
└── .gitignore
```

## Quick start (backend)

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate          # Windows
# source venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
copy samsung.env.example samsung.env   # edit JWT_SECRET + SMTP
python -m app.seed
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
- CORS enabled for Vite dev server: `http://localhost:5173`

See [backend/README.md](backend/README.md) for full setup (Tesseract, Ollama, Pinecone, SMTP).

## Quick start (frontend)

```bash
cd frontend
npm install
copy .env.example .env.local   # optional; defaults to http://localhost:8000
npm run dev
```

- App: http://localhost:5173
- Requires backend running on port 8000 with CORS enabled for `5173`

Stack: Vite, React, TypeScript, Tailwind v4, Framer Motion, Recharts, React Query, Axios.

## Tech stack

| Layer | Technology |
|-------|------------|
| API | FastAPI, Pydantic v2, SQLAlchemy 2 |
| Auth | JWT (access + refresh), bcrypt |
| LLM | Local Ollama — `llama3.1:8b` |
| Embeddings | Ollama — `nomic-embed-text` (768-dim) |
| Vector DB | Pinecone serverless (`medical-rag`, optional) |
| Orchestration | LangGraph (11-node analysis pipeline) |
| OCR | pdfplumber (PDF), pytesseract (images) |
| DB | SQLite (dev); swap via `DATABASE_URL` |

**No paid LLM or embedding APIs** — all inference runs through local Ollama.

## API overview

| Prefix | Purpose |
|--------|---------|
| `POST /api/auth/*` | Register, login, refresh, forgot/reset password |
| `GET/PUT /api/patients/me` | Patient profile |
| `POST /api/reports` | Upload lab report (multipart) → OCR → parsed values |
| `POST/GET /api/vitals` | Record and list vitals |
| `GET/POST /api/questionnaire` | Dynamic questions + responses |
| `POST /api/analysis` | Full LangGraph analysis (includes `disclaimer`) |
| `GET /api/history/*` | Report history + trend series |

## Prerequisites

1. **Python 3.11+**
2. **Tesseract OCR** (OS binary — pip alone is not enough)
   - Ubuntu: `sudo apt-get install tesseract-ocr`
   - macOS: `brew install tesseract`
   - Windows: [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
3. **Ollama** (for analysis LLM + embeddings)
   ```bash
   ollama serve
   ollama pull llama3.1:8b
   ollama pull nomic-embed-text
   ```
4. **SMTP** (required for password-reset emails) — configure in `samsung.env`
5. **Pinecone** (optional) — set `PINECONE_API_KEY` for RAG; pipeline degrades gracefully without it

## Configuration

Copy `backend/samsung.env.example` → `backend/samsung.env` and set at minimum:

- `JWT_SECRET` — random secret for token signing
- `SMTP_HOST`, `SMTP_FROM`, `SMTP_USER`, `SMTP_PASSWORD` — for forgot-password emails

Optional: `PINECONE_API_KEY`, `NCBI_API_KEY` (PubMed seeder rate limits).

## Seed data

```bash
cd backend
python -m app.seed          # reference ranges, disease KG, test catalog
python -m app.ai.rag.pubmed_seeder   # Pinecone pubmed + diseases namespaces (needs Ollama + Pinecone)
```

## License

See repository license file if present.
