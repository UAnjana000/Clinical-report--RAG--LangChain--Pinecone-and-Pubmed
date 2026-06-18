# DeepCare Backend

Clinical decision-support API (informational only, not a medical diagnosis).

## Quick start

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy samsung.env.example samsung.env
# Edit samsung.env: set JWT_SECRET and SMTP settings
python -m app.seed
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

API docs: http://127.0.0.1:8000/docs

## Environment (`samsung.env`)

| Key | Purpose |
|-----|---------|
| `JWT_SECRET` | Required for auth tokens |
| `DATABASE_URL` | Default `sqlite:///./deepcare.db` |
| `SMTP_*` | Required for password-reset emails |
| `OLLAMA_BASE_URL` | Local Ollama for analysis |
| `PINECONE_API_KEY` | Optional; RAG degrades gracefully if unset |

## OCR / report upload

Report upload uses **pdfplumber** (PDF) and **pytesseract** (images). The pip package alone is not enough — install the **Tesseract OS binary**:

- Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
- macOS: `brew install tesseract`
- Windows: install from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki) and ensure `tesseract` is on `PATH`

## Analysis (Ollama)

Before `POST /api/analysis` returns LLM-generated text (not just deterministic fallbacks):

```bash
ollama serve
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

## Dev database recreate

After schema changes (e.g. new vitals columns), delete `deepcare.db` and re-seed:

```bash
del deepcare.db          # Windows
python -m app.seed
```

## API routes

| Prefix | Endpoints |
|--------|-----------|
| `/api/auth` | register, login, refresh, forgot-password, reset-password |
| `/api/patients` | GET/PUT `/me` |
| `/api/reports` | upload (multipart), list, get |
| `/api/vitals` | create, list history |
| `/api/questionnaire` | GET `/{report_id}`, POST responses |
| `/api/analysis` | POST (runs `run_analysis`, includes `disclaimer`) |
| `/api/history` | GET `/reports`, GET `/trends` |

CORS is enabled for `http://localhost:5173` (Vite dev server).

## Disclaimer

All analysis responses include a decision-support disclaimer. This tool does not provide medical diagnoses.
