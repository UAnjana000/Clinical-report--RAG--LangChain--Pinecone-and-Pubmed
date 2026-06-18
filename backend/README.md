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

Copy from `samsung.env.example`. Load is automatic via pydantic-settings.

### Required

| Key | Description |
|-----|-------------|
| `JWT_SECRET` | Secret for signing access/refresh/reset tokens |
| `SMTP_HOST` | SMTP server hostname |
| `SMTP_FROM` | Sender address for password-reset emails |
| `SMTP_USER` / `SMTP_PASSWORD` | SMTP credentials (if your server requires auth) |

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

### Ollama (local LLM + embeddings)

| Key | Default | Description |
|-----|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API base |
| `OLLAMA_CHAT_MODEL` | `llama3.1:8b` | Chat model for questionnaire phrasing, rationale, report text |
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

### Other

| Key | Description |
|-----|-------------|
| `NCBI_API_KEY` | Optional; higher PubMed E-utilities rate limit for RAG seeder |
| `SMTP_PORT` | Default `587` |
| `SMTP_TLS` | Default `true` |

---

## Prerequisites

### 1. Tesseract OCR (report upload)

Report upload uses **pdfplumber** (PDF text) and **pytesseract** (image OCR). The pip package alone is **not** enough — install the **Tesseract OS binary**:

| OS | Command |
|----|---------|
| Ubuntu/Debian | `sudo apt-get install tesseract-ocr` |
| macOS | `brew install tesseract` |
| Windows | Install from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki) and add `tesseract` to `PATH` |

Without Tesseract, image uploads (JPG/PNG) return 422. PDFs with embedded text may still work via pdfplumber.

### 2. Ollama (analysis)

Before `POST /api/analysis` returns LLM-generated prose (not just deterministic templates):

```bash
ollama serve
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

The pipeline completes even if Ollama is down — LLM nodes fall back to template text; RAG returns empty citations.

### 3. Pinecone (optional RAG)

```bash
# Set PINECONE_API_KEY in samsung.env, then:
python -m app.ai.rag.pubmed_seeder
```

Seeds `pubmed` and `diseases` namespaces. Requires Ollama for embeddings.

### 4. SMTP (password reset)

`POST /api/auth/forgot-password` sends a real email with a reset link. Configure all `SMTP_*` keys. Returns 503 if SMTP is not configured.

---

## Database seed & recreate

```bash
python -m app.seed
```

Populates (idempotent):

- **ReferenceRanges** — CBC, lipids, HbA1c, thyroid, LFT, KFT, iron/B12
- **Diseases** — 9-condition knowledge graph (symptoms, markers, tests, specialist)
- **TestCatalog** — 10 tests with illustrative INR costs

After schema changes (e.g. new vitals columns), recreate the dev DB:

```bash
# Stop uvicorn first if the DB is locked
del deepcare.db          # Windows
rm deepcare.db           # macOS/Linux
python -m app.seed
```

No Alembic yet — `create_all()` runs on startup.

---

## API routes

All routes under `/api` unless noted. Protected routes require `Authorization: Bearer <access_token>`.

### Auth — `/api/auth`

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/register` | No | Create account (`UserCreate` body) |
| POST | `/login` | No | Returns `access_token` + `refresh_token` |
| POST | `/refresh` | No | Exchange refresh token for new pair |
| POST | `/forgot-password` | No | Email reset link (SMTP required) |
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

Upload flow: save `ReportFile` → OCR → `medical_parser` → `MedicalValues` + `TrendHistory`. Unreadable files → **422**.

### Vitals — `/api/vitals`

| Method | Path | Description |
|--------|------|-------------|
| POST | `` | Record vitals (HR, BP, temp, SpO2, blood sugar, BMI, respiratory rate, …) |
| GET | `` | History (newest first) |

### Questionnaire — `/api/questionnaire`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/{report_id}` | Rule-driven question branches from abnormal findings |
| POST | `` | Submit responses (`report_id` + list of finding/question/answer) |

### Analysis — `/api/analysis`

| Method | Path | Description |
|--------|------|-------------|
| POST | `` | Body: `{ "report_id": int }` — runs LangGraph `run_analysis()` |

Response includes `conditions`, `confidence`, `reasoning`, `citations`, `recommended_tests`, `cost`, `burden`, `report`, and **`disclaimer`**.

### History — `/api/history`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/reports` | Report history |
| GET | `/trends` | Trend series for Hb, HbA1c, TSH, cholesterol with `improving` / `worsening` / `stable` |

### Health

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Status + full disclaimer (no auth) |

---

## Architecture

```
Upload → OCR → medical_parser → MedicalValues
                                      ↓
                              abnormality engine (Python)
                                      ↓
                              questionnaire branches (Python; LLM rephrases only)
                                      ↓
                              RAG retrieval (Ollama embed → Pinecone)
                                      ↓
                              disease ranking (Python probabilities; LLM rationale only)
                                      ↓
                              cost + burden + trends (Python)
                                      ↓
                              report narrative (LLM, validated JSON)
```

Deterministic medical logic (reference checks, cost math, burden score, trend direction, disease probabilities) is **never** an LLM call.

LangGraph nodes (in order): `load_patient_data` → `detect_abnormalities` → `generate_questionnaire` → `retrieve_evidence` → `match_diseases` → `rank_conditions` → `recommend_tests` → `compute_cost` → `analyze_burden` → `analyze_trends` → `generate_report`.

---

## Error handling

| Condition | HTTP | Response |
|-----------|------|----------|
| Bad input / auth | 4xx | `{"detail": "..."}` |
| Ollama / Pinecone unavailable | 503 | Clean message, no stack trace |
| Database error | 500 | `"A database error occurred."` |
| Unhandled | 500 | `"An internal server error occurred."` |

---

## Project structure

```
app/
├── main.py              # FastAPI app, CORS, exception handlers
├── config.py            # samsung.env settings
├── api/
│   ├── deps.py          # get_current_user (JWT)
│   └── routers/         # auth, patients, reports, vitals, questionnaire, analysis, history
├── core/
│   ├── security.py      # bcrypt + JWT
│   └── email.py         # SMTP password reset
├── services/
│   ├── ocr.py           # pdfplumber + pytesseract
│   ├── medical_parser.py
│   └── trends.py        # improving/worsening/stable labels
├── ai/
│   ├── ollama_client.py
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
