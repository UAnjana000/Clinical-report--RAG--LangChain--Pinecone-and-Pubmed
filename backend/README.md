# DeepCare Backend

FastAPI backend for clinical decision support. All analysis output carries a disclaimer: **informational clinical decision support, not a medical diagnosis.**

## Quick start

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate          # Windows
# source venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
copy samsung.env.example samsung.env
# Edit samsung.env — see Environment section below
python -m app.seed
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/docs | Swagger UI |
| http://127.0.0.1:8000/health | Health + disclaimer |

CORS is enabled for `http://localhost:5173` (Vite dev frontend).

---

## Environment (`samsung.env`)

Copy from `samsung.env.example`. Load is automatic via pydantic-settings (absolute path in `config.py`).

### Required

| Key | Description |
|-----|-------------|
| `JWT_SECRET` | Secret for signing access/refresh/reset tokens |

### Recommended

| Key | Description |
|-----|-------------|
| `GROQ_API_KEY` | Groq API key for LLM prose (questionnaire phrasing, rationale, report text) |
| `GROQ_CHAT_MODEL` | Default `llama-3.3-70b-versatile` |

### Database & uploads

| Key | Default | Description |
|-----|---------|-------------|
| `DATABASE_URL` | `sqlite:///./deepcare.db` | SQLAlchemy connection string |
| `UPLOAD_DIR` | `./uploads` | Stored report files (gitignored) |

### Auth & CORS

| Key | Default | Description |
|-----|---------|-------------|
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Access token TTL |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token TTL |
| `RESET_TOKEN_EXPIRE_MINUTES` | `30` | Password-reset token TTL |
| `FRONTEND_URL` | `http://localhost:5173` | Base URL for reset links in emails |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed origins |

### Groq (chat LLM)

| Key | Default | Description |
|-----|---------|-------------|
| `GROQ_API_KEY` | _(empty)_ | Groq API key; leave empty to fall back to template text |
| `GROQ_CHAT_MODEL` | `llama-3.3-70b-versatile` | Chat model for questionnaire phrasing, rationale, report text |
| `GROQ_TIMEOUT` | `60` | Request timeout (seconds) |

### Ollama (embeddings only)

| Key | Default | Description |
|-----|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API base |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | 768-dim embeddings |
| `OLLAMA_TIMEOUT` | `120` | Request timeout (seconds) |

### Pinecone (optional RAG)

| Key | Default | Description |
|-----|---------|-------------|
| `PINECONE_API_KEY` | _(empty)_ | Leave empty to skip RAG; analysis still runs with deterministic fallbacks |
| `PINECONE_INDEX_NAME` | `medical-rag` | Serverless index name |
| `PINECONE_CLOUD` | `aws` | Serverless cloud |
| `PINECONE_REGION` | `us-east-1` | Serverless region |
| `EMBED_DIM` | `768` | Must match `nomic-embed-text` |

### SMTP (optional — password reset)

| Key | Description |
|-----|-------------|
| `SMTP_HOST`, `SMTP_FROM`, `SMTP_USER`, `SMTP_PASSWORD` | Password-reset emails; endpoint returns generic 200 if not configured |
| `SMTP_PORT` | Default `587` |
| `SMTP_TLS` | Default `true` |

### Other

| Key | Description |
|-----|-------------|
| `NCBI_API_KEY` | Optional; higher PubMed E-utilities rate limit for RAG seeder |

---

## Prerequisites

### 1. Tesseract OCR (report upload)

Report upload uses **pdfplumber** (PDF text) and **pytesseract** (image OCR). Install the **Tesseract OS binary**:

| OS | Command |
|----|---------|
| Ubuntu/Debian | `sudo apt-get install tesseract-ocr` |
| macOS | `brew install tesseract` |
| Windows | [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki) |

Without Tesseract, image uploads (JPG/PNG) return 422. PDFs with embedded text may still work via pdfplumber.

### 2. Groq (LLM prose)

Set `GROQ_API_KEY` in `samsung.env`. The pipeline completes without it — LLM nodes fall back to template text.

### 3. Ollama (embeddings)

```bash
ollama serve
ollama pull nomic-embed-text
```

Required only for RAG embeddings. Analysis completes without Ollama — RAG returns empty citations.

### 4. Pinecone (optional RAG)

```bash
# Set PINECONE_API_KEY in samsung.env, then:
python -m app.ai.rag.pubmed_seeder
```

Seeds `pubmed` and `diseases` namespaces. Requires Ollama for embeddings.

---

## Database seed

```bash
python -m app.seed
```

Populates (idempotent):

- **ReferenceRanges** — CBC, lipids, HbA1c, thyroid, LFT, KFT, iron/B12
- **Diseases** — 9-condition knowledge graph (symptoms, markers, tests, specialist)
- **TestCatalog** — 10 tests with illustrative INR costs

After schema changes, recreate the dev DB:

```bash
# Stop uvicorn first if the DB is locked
del deepcare.db          # Windows
rm deepcare.db           # macOS/Linux
python -m app.seed
```

---

## API routes

All routes under `/api` unless noted. Protected routes require `Authorization: Bearer <access_token>`.

### Auth — `/api/auth`

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/register` | No | Create account |
| POST | `/login` | No | Returns `access_token` + `refresh_token` |
| POST | `/refresh` | No | Exchange refresh token for new pair |
| POST | `/forgot-password` | No | Email reset link (SMTP optional) |
| POST | `/reset-password` | No | Set new password with reset token |

### Patients — `/api/patients`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/me` | Read profile |
| PUT | `/me` | Update name, age, gender, height, weight, city, state |

### Reports — `/api/reports`

| Method | Path | Description |
|--------|------|-------------|
| POST | `` | Multipart: `file` (PDF/JPG/PNG), `title`, optional `report_type` |
| GET | `` | List user's reports |
| GET | `/{report_id}` | Get one report |

### Vitals — `/api/vitals`

| Method | Path | Description |
|--------|------|-------------|
| POST | `` | Record vitals |
| GET | `` | History (newest first) |

### Questionnaire — `/api/questionnaire`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/{report_id}` | Rule-driven question branches from abnormal findings |
| POST | `` | Submit responses |

### Analysis — `/api/analysis`

| Method | Path | Description |
|--------|------|-------------|
| POST | `` | Body: `{ "report_id": int }` — runs LangGraph `run_analysis()` |

Response includes `conditions`, `confidence`, `reasoning`, `citations`, `recommended_tests`, `cost`, `burden`, `report`, and **`disclaimer`**.

### History — `/api/history`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/reports` | Report history |
| GET | `/trends` | Trend series with `improving` / `worsening` / `stable` |

### Health

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Status + disclaimer (no auth) |

---

## Architecture

```
Upload → OCR → medical_parser → MedicalValues
                                      ↓
                              abnormality engine (Python)
                                      ↓
                              questionnaire branches (Python; Groq rephrases only)
                                      ↓
                              RAG retrieval (Ollama embed → Pinecone)
                                      ↓
                              disease ranking (Python probabilities; Groq rationale only)
                                      ↓
                              cost + burden + trends (Python)
                                      ↓
                              report narrative (Groq, validated JSON)
```

Deterministic medical logic is **never** an LLM call.

LangGraph nodes: `load_patient_data` → `detect_abnormalities` → `generate_questionnaire` → `retrieve_evidence` → `match_diseases` → `rank_conditions` → `recommend_tests` → `compute_cost` → `analyze_burden` → `analyze_trends` → `generate_report`.

---

## Project structure

```
app/
├── main.py              # FastAPI app, CORS, exception handlers
├── config.py            # samsung.env settings
├── api/routers/         # auth, patients, reports, vitals, questionnaire, analysis, history
├── core/                # bcrypt + JWT, SMTP password reset
├── services/            # ocr, medical_parser, trends
├── ai/
│   ├── ollama_client.py # Groq chat + Ollama embeddings
│   ├── pinecone_service.py
│   ├── logic/           # abnormality, questionnaire, cost, burden, trend, ranking
│   ├── rag/             # retriever, pubmed_seeder
│   └── graph/           # LangGraph build + run_analysis
├── models/              # SQLAlchemy ORM
├── schemas/             # Pydantic v2
├── seed/                # python -m app.seed
└── utils/disclaimer.py  # Verbatim disclaimer text
```

---

## Disclaimer

> This tool provides informational clinical decision support based on submitted reports and vitals. It is **not a medical diagnosis** and does not replace evaluation by a qualified clinician. Reference ranges, probabilities, and cost estimates are indicative and may differ from your lab and region. Consult a licensed healthcare professional before making any health decision.

Every analysis response includes a `disclaimer` field with this text.
