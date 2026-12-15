# DeepCare

AI-powered clinical **decision support** for lab reports and vitals.

DeepCare ingests blood-work reports (PDF/JPG/PNG), extracts values via OCR, flags abnormalities against reference ranges, generates follow-up questionnaires, ranks candidate conditions with a LangGraph pipeline, and returns test recommendations with cost and burden estimates.

> **Disclaimer:** This tool provides informational clinical decision support. It is not a medical diagnosis and does not replace evaluation by a qualified clinician. Consult a licensed healthcare professional before making any health decision.

---

## Screenshots

| Login / Register | Dashboard |
|---|---|
| ![Login](assets/screenshots/login.png) | ![Dashboard](assets/screenshots/dashboard.png) |

| Upload Report | Analysis |
|---|---|
| ![Upload](assets/screenshots/upload.png) | ![Analysis](assets/screenshots/analysis.png) |

| History | Settings |
|---|---|
| ![History](assets/screenshots/history.png) | ![Settings](assets/screenshots/settings.png) |

---

## Features

- **Report ingestion** — Upload PDF or image lab reports; OCR extracts structured values  
- **Abnormality detection** — Compares analytes against seeded reference ranges (CBC, lipids, thyroid, LFT, KFT, and more)
- **Dynamic questionnaire** — Rule-driven follow-up questions based on abnormal findings
- **Condition ranking** — Deterministic Python scoring with LLM-generated rationale prose
- **Test recommendations** — Suggested follow-up tests with illustrative INR cost and turnaround
- **Burden & trend analysis** — Composite burden score and improving/worsening/stable trend labels
- **Optional RAG** — Pinecone retrieval with Ollama embeddings for evidence citations
- **Patient dashboard** — Report history, trend charts, profile settings, and persistent disclaimer

---

## Tech stack

| Layer | Technology |
|-------|------------|
| API | FastAPI, Pydantic v2, SQLAlchemy 2 |
| Auth | JWT (access + refresh), bcrypt |
| Chat LLM | Groq API — `llama-3.3-70b-versatile` (via `groq` SDK) |
| Embeddings | Local Ollama — `nomic-embed-text` (768-dim) |
| Vector DB | Pinecone serverless (`medical-rag`, optional) |
| Orchestration | LangGraph (11-node analysis pipeline) |
| OCR | pdfplumber (PDF), pytesseract (images) |
| Database | SQLite (dev);|
|Frontend | Vite, React 19, TypeScript, Tailwind v4, Framer Motion, Recharts, React Query, Axios|

**Chat prose requires a Groq API key.** Embeddings run locally through Ollama. Without Groq, the pipeline falls back to template text. Without Ollama or Pinecone, RAG citations are skipped.

---

## Architecture

```mermaid
flowchart TD
    upload[Upload PDF or image] --> ocr[OCR and medical parser]
    ocr --> values[MedicalValues stored]
    values --> abnorm[Abnormality engine Python]
    abnorm --> quest[Questionnaire branches Python]
    quest --> rag[RAG retrieval Ollama embed to Pinecone]
    rag --> rank[Disease ranking Python probabilities]
    rank --> tests[Recommend tests and price]
    tests --> cost[Compute cost Python]
    cost --> burden[Analyze burden Python]
    burden --> trend[Analyze trends Python]
    trend --> report[Generate report Groq prose]
    report --> response[Analysis response with disclaimer]
```

**LangGraph pipeline (11 nodes, in order):**

`load_patient_data` → `detect_abnormalities` → `generate_questionnaire` → `retrieve_evidence` → `match_diseases` → `rank_conditions` → `recommend_tests` → `compute_cost` → `analyze_burden` → `analyze_trends` → `generate_report`

Deterministic medical logic (reference checks, probabilities, cost math, burden score, trend direction) is **pure Python** — never an LLM call. The LLM only writes prose (questionnaire phrasing, rationale, report narrative).

---

## Repository layout

```
DeepCare/
├── backend/                 # FastAPI API, AI pipeline, seed data
│   ├── app/
│   │   ├── api/routers/     # REST endpoints
│   │   ├── ai/graph/        # LangGraph pipeline
│   │   ├── ai/logic/        # Pure Python medical logic
│   │   ├── ai/rag/          # Ollama embeddings → Pinecone
│   │   ├── core/            # JWT, SMTP email
│   │   ├── models/          # SQLAlchemy ORM
│   │   ├── schemas/         # Pydantic v2
│   │   ├── seed/            # Reference data (python -m app.seed)
│   │   └── services/        # OCR, parser, trends
│   ├── samsung.env.example  # Config template (copy to samsung.env)
│   └── requirements.txt
├── frontend/                # Vite + React dashboard
│   └── src/
│       ├── pages/           # Login, Dashboard, Upload, Analysis, History, Settings
│       ├── components/      # Cards, charts, disclaimer, questionnaire
│       └── services/        # Axios API clients
├── assets/screenshots/      # README screenshots (add your PNGs here)
└── README.md
```

---

## Prerequisites

| Prerequisite | Purpose | If missing |
|---|---|---|
| **Python 3.11+** | Backend runtime | Required |
| **Node.js 18+** | Frontend dev server | Required |
| **Groq API key** | LLM prose (questionnaire, rationale, report) | Falls back to template text |
| **Tesseract OCR** (OS binary) | Image upload OCR (JPG/PNG) | Image uploads fail; PDFs still work |
| **Ollama** + `nomic-embed-text` | 768-dim RAG embeddings | RAG returns empty citations |
| **Pinecone API key** | Vector retrieval | Analysis completes without citations |
| **SMTP credentials** | Password-reset emails | Forgot-password returns generic 200 |

### Install Tesseract

| OS | Command |
|----|---------|
| Ubuntu/Debian | `sudo apt-get install tesseract-ocr` |
| macOS | `brew install tesseract` |
| Windows | [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki) — add to `PATH` |

### Install Ollama (embeddings only)

```bash
ollama serve
ollama pull nomic-embed-text
```

---

## Setup

### 1. Backend

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate          # Windows
# source venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
copy samsung.env.example samsung.env   # Windows
# cp samsung.env.example samsung.env   # macOS/Linux
```

Edit `backend/samsung.env` — set at minimum:

| Key | Description |
|-----|-------------|
| `JWT_SECRET` | Random secret for JWT signing (required) |
| `GROQ_API_KEY` | Groq API key for LLM prose (recommended) |

Seed the database and start the server:

```bash
python -m app.seed
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/docs | Swagger UI |
| http://127.0.0.1:8000/health | Health check (shows `seed_warning` if DB is empty) |

### 2. Frontend

```bash
cd frontend
npm install
copy .env.example .env.local   # optional; defaults to http://localhost:8000
npm run dev
```

Open http://localhost:5173 — the frontend expects the backend on port 8000 with CORS enabled for `5173`.

---

## Configuration

Copy `backend/samsung.env.example` → `backend/samsung.env`. Key variables:

| Key | Default | Description |
|-----|---------|-------------|
| `JWT_SECRET` | _(empty)_ | **Required** — JWT signing secret |
| `GROQ_API_KEY` | _(empty)_ | Groq API key for chat prose |
| `GROQ_CHAT_MODEL` | `llama-3.3-70b-versatile` | Groq chat model |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server for embeddings |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | 768-dim embedding model |
| `PINECONE_API_KEY` | _(empty)_ | Optional — enables RAG citations |
| `DATABASE_URL` | `sqlite:///./deepcare.db` | SQLAlchemy connection string |
| `SMTP_*` | _(empty)_ | Optional — password-reset emails |

Frontend: set `VITE_API_BASE_URL` in `frontend/.env.local` if the API is not at `http://localhost:8000`.

See [backend/README.md](backend/README.md) for the full environment reference.

---

## Deploy the demo

1. Import this GitHub repository into Vercel. Set the root directory to `frontend` and use the Vite preset. The project configuration supports direct links to React Router pages.
2. Import the same repository into Render as a Blueprint. Set `FRONTEND_URL` and `CORS_ORIGINS` to the Vercel production origin, with no trailing slash. The Blueprint generates `JWT_SECRET`, installs Tesseract, seeds the reference database on startup, and checks `/health`.
3. Set `VITE_API_BASE_URL` in the Vercel production environment to the Render service origin, with no trailing slash or `/api` suffix. Redeploy Vercel after setting the variable.

The free Render service stores SQLite and report files on its ephemeral filesystem. Accounts, history, and uploads can be lost when the instance restarts or redeploys. Use synthetic reports for this demo. Groq prose, Pinecone citations, and password-reset email require their respective backend credentials and services.

---

## Usage

1. **Sign in** — Create an account at `/register` or select **Log in as guest** at `/login`
2. **Start at Home** — Read about DeepCare and download the synthetic lab report
3. **Upload a report** — Open `/upload` and select **Use sample report**, or attach a PDF or image
4. **Answer questionnaire** — If abnormal findings are detected, complete the follow-up questions
5. **Run analysis** — Open `/analysis?reportId=<id>` to run the LangGraph pipeline
6. **Review results** — View ranked conditions, recommended tests, cost/burden estimates, citations, and disclaimer
7. **Track trends** — Visit `/history` for report history and trend charts (Hb, HbA1c, TSH, cholesterol)
8. **Update profile** — Edit name, age, gender, and vitals at `/settings`

Every analysis response includes a `disclaimer` field. The UI renders it prominently on the Analysis page.

---

## API overview

| Prefix | Purpose |
|--------|---------|
| `POST /api/auth/*` | Register, login, guest login, refresh, forgot/reset password |
| `GET/PUT /api/patients/me` | Patient profile |
| `POST /api/reports` | Upload lab report (multipart) → OCR → parsed values |
| `POST/GET /api/vitals` | Record and list vitals |
| `GET/POST /api/questionnaire` | Dynamic questions + responses |
| `POST /api/analysis` | Full LangGraph analysis |
| `GET /api/history/*` | Report history + trend series |
| `GET /health` | Health check + disclaimer |

Full route documentation: [backend/README.md](backend/README.md) and http://127.0.0.1:8000/docs

---

## Seed data

```bash
cd backend
python -m app.seed
```

Populates (idempotent — safe to run multiple times):

- **ReferenceRanges** — 38 analytes across CBC, lipids, HbA1c, thyroid, LFT, KFT, iron/B12
- **Diseases** — 9 conditions with markers, symptoms, specialist, recommended tests
- **TestCatalog** — 10 tests with illustrative INR costs and turnaround times

Optional — seed Pinecone for RAG (requires Ollama + Pinecone API key):

```bash
python -m app.ai.rag.pubmed_seeder
```

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Login returns 500 | `JWT_SECRET` not set | Set a non-empty value in `samsung.env` |
| Empty analysis conditions | Seed data not loaded | Run `python -m app.seed` |
| Image upload returns 422 | Tesseract not installed | Install Tesseract OS binary |
| Template text instead of LLM prose | Groq unavailable or no API key | Set `GROQ_API_KEY` in `samsung.env` |
| No RAG citations | Ollama or Pinecone not configured | Start Ollama, pull `nomic-embed-text`, set `PINECONE_API_KEY` |
| `/health` shows `seed_warning` | Empty reference tables | Run `python -m app.seed` |
| Forgot-password does nothing | SMTP not configured | Set `SMTP_*` keys; endpoint returns generic 200 either way |

---

## Further reading

- [backend/README.md](backend/README.md) — Detailed backend setup, env vars, API routes, architecture
- [frontend/README.md](frontend/README.md) — Frontend setup, pages, auth, theme
