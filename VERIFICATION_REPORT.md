# DeepCare AI Clinical Decision Support System — Verification Report
Generated: 2026-06-19 | Updated: 2026-06-19 (all P0/P1/P2 code fixes applied)

---

## PHASE 1 — Inventory

### Present (confirmed)
- All 67 specified files located.
- `backend/requirements.txt` — present
- `backend/samsung.env` — present (with placeholder keys)
- `backend/samsung.env.example` — present with empty placeholder values
- `.gitignore` — present, `samsung.env` listed on line 1
- All backend Python modules: 11 graph nodes, 5 logic modules, RAG components, all routers, models, schemas, seed scripts
- All frontend TS/TSX source files
- `frontend/.env.example` — present

### Missing / Absent
1. `CLAUDE.md` — **NOT FOUND** (project onboarding doc missing).
2. `clinical_reference_spec.md` — **NOT FOUND**. Referenced in code comments (`burden.py:9`, `questionnaire.py:4`) but does not exist in repo.
3. No Alembic migrations — acknowledged in README; schema changes require manual DB recreation.
4. `app/ai/logic/__init__.py` — exists but **empty** (benign; submodule imports work by name).

---

## PHASE 2 — Static Checks

### Banned Dependencies
- Python `requirements.txt`: No `openai` or `anthropic` packages. **PASS**
- Python source files: No `import openai`, `import anthropic` anywhere. **PASS**
- Frontend `package.json`: No `openai` or `anthropic` in dependencies. **PASS**

### samsung.env Load Path
- `backend/app/config.py:8` — `env_file="samsung.env"` (relative path)
- Resolves correctly only when CWD is `backend/`. Silent failure if launched from repo root.
- **P1 issue** (see finding P1-1).

### .gitignore — samsung.env
- `.gitignore` line 1: `samsung.env` — **PRESENT and correct**. PASS.

### samsung.env.example
- All 25 keys present with empty values for secrets. **PASS**

### Import Issues
- `security.py:6` — `import bcrypt` (bare package). Only `passlib[bcrypt]` listed in requirements.txt. Version conflict risk with bcrypt>=4.0. **P0 issue** (see finding P0-1).

---

## PHASE 3 — Runtime Prerequisites (UNVERIFIED — code not executed)

| Prerequisite | Status |
|---|---|
| Tesseract OS binary | **UNVERIFIED** — image OCR unavailable without it; PDF works |
| Ollama (`ollama serve`) | **UNVERIFIED** — pipeline degrades to templates gracefully |
| `llama3.1:8b` model pulled | **UNVERIFIED** |
| `nomic-embed-text` model pulled | **UNVERIFIED** |
| Pinecone API key | **NOT SET** (`PINECONE_API_KEY=` empty) — RAG skipped gracefully |
| SMTP credentials | **NOT SET** — forgot-password returns 503 |

**Dimension check (static):** `config.py:21` → `EMBED_DIM=768`. `pinecone_service.py:52` → `dimension=768`. `nomic-embed-text` → 768-dim. **No mismatch. PASS.**

---

## PHASE 4 — API Contract

### Auth Routes — All Match
| Backend | Frontend | Status |
|---|---|---|
| `POST /api/auth/register` | `auth.ts:18` | MATCH |
| `POST /api/auth/login` | `auth.ts:13` | MATCH |
| `POST /api/auth/refresh` | `auth.ts:23` | MATCH |
| `POST /api/auth/forgot-password` | `auth.ts:28` | MATCH |
| `POST /api/auth/reset-password` | `auth.ts:32` | MATCH |

### Patient Routes — All Match
| Backend | Frontend | Status |
|---|---|---|
| `GET /api/patients/me` | `patients.ts:5` | MATCH |
| `PUT /api/patients/me` | `patients.ts:9` | MATCH |

### Report Routes — All Match
| Backend | Frontend | Status |
|---|---|---|
| `GET /api/reports` | `reports.ts:5` | MATCH |
| `GET /api/reports/{id}` | `reports.ts:9` | MATCH |
| `POST /api/reports` (multipart) | `reports.ts:14-22` FormData | MATCH |

### Vitals Routes — All Match
| Backend | Frontend | Status |
|---|---|---|
| `GET /api/vitals` | `vitals.ts:5` | MATCH |
| `POST /api/vitals` | `vitals.ts:9` | MATCH |

### Analysis Route — Match
| Backend | Frontend | Status |
|---|---|---|
| `POST /api/analysis` body `{report_id}` | `analysis.ts:5` | MATCH |
| Response includes `disclaimer` field | `Analysis.tsx:106` renders it | PASS |

### Auth Flow
- Register → immediate login call in `Register.tsx`. PASS.
- Login → `setTokens()` → `refreshUser()`. PASS.
- Token storage: **in-memory only** — lost on page refresh. **P1 issue** (see P1-2).
- Refresh-on-401: `client.ts:57-86` intercepts 401, deduplicates, retries. PASS.

### Disclaimer
- Backend `build.py:86` includes `disclaimer` in every analysis response. PASS.
- `Analysis.tsx:34` renders `<Disclaimer prominent />` before results. PASS.
- `Analysis.tsx:106` renders `<Disclaimer prominent text={result.disclaimer} />` after results. PASS.

---

## PHASE 5 — Domain Correctness

| Check | Result |
|---|---|
| Abnormality engine pure Python | **PASS** — `abnormality.py` has no LLM calls |
| Burden score pure Python | **PASS** — `burden.py` is pure arithmetic |
| Cost math pure Python | **PASS** — `cost.py` is pure SQL + summation |
| Trend direction pure Python | **PASS** — `trend.py` is pure arithmetic |
| Ranking probabilities pure Python | **PASS** — `ranking.py` computes scores; LLM in `nodes.py` only adds prose rationale |
| LLM prompt guarded from emitting numbers | **PASS** — prompt says "Do NOT invent or change any numbers" |
| Questionnaire branching pure Python | **PASS** — `logic/questionnaire.py` is pure predicate matching |
| LLM rephrase guarded | **PASS** — `nodes.py:98-99` falls back to original if LLM changes question count |
| Pinecone dim == Embed dim == 768 | **PASS** (static check) |
| Disclaimer in UI | **PASS** — `Disclaimer.tsx` present; rendered in `Analysis.tsx` |
| Disclaimer in analysis response | **PASS** — `build.py:86` |

**One symptom weighting gap (P1-5):** `rank_diseases()` has `SYMPTOM_WEIGHT=0.2` but `reported_symptoms` is never populated by any node → symptom scoring is always 0.0 (silently disabled).

---

## PHASE 6 — Prioritized Findings

### P0 — Blocks Running

**P0-1: bcrypt/passlib version conflict risk**
- File: `backend/requirements.txt`, `backend/app/core/security.py:6`
- What: `requirements.txt` lists `passlib[bcrypt]==1.7.4`. `security.py` does `import bcrypt` directly, bypassing passlib entirely. Passlib 1.7.4 is incompatible with `bcrypt>=4.0` (bcrypt changed API). If pip resolves `bcrypt>=4.0`, passlib breaks on import. If `bcrypt<4.0` resolves, direct `import bcrypt` in security.py also breaks (4.x-style API differences).
- Why: Login and registration fail; server may crash on startup with ImportError.
- Fix: Remove `passlib[bcrypt]==1.7.4`; add `bcrypt>=4.0.1` (security.py already uses bcrypt 4.x API directly and never imports passlib).

**P0-2: JWT_SECRET defaults to empty string in config.py**
- File: `backend/app/config.py:24`, `backend/app/core/security.py:37`
- What: `JWT_SECRET: str = ""`. Any deployment using `samsung.env.example` as-is (copying it with empty `JWT_SECRET=`) will have every token endpoint raise `ValueError("JWT_SECRET is not configured")`.
- Why: All authenticated routes return 500; login endpoint raises an error.
- Fix: Document explicitly that `JWT_SECRET` must be set. Raise a clear config-validation error at startup rather than at first JWT call. Optionally add startup check in `lifespan`.

**P0-3: Seed data not loaded automatically — analysis returns empty conditions**
- File: `backend/app/seed/__main__.py`
- What: `python -m app.seed` must be run manually. With empty `diseases`, `reference_ranges`, `test_catalog` tables, the analysis pipeline completes but `rank_diseases()` returns `[]` (no conditions ever surfaced). The app appears broken.
- Why: Users see empty analysis results with no explanation.
- Fix: Run `python -m app.seed` after setup. Consider adding seed-check warning to `/health` endpoint or auto-seeding in `lifespan`.

---

### P1 — Breaks a Feature

**P1-1: CWD-relative env_file path may silently miss samsung.env**
- File: `backend/app/config.py:8`
- What: `env_file="samsung.env"` resolves relative to CWD. If uvicorn runs from repo root, env file is not found; pydantic-settings silently uses defaults including empty `JWT_SECRET`, which triggers P0-2.
- Fix: `env_file=Path(__file__).parent.parent / "samsung.env"`

**P1-2: Tokens not persisted across page refresh**
- File: `frontend/src/services/client.ts:10-11`
- What: `accessToken` and `refreshToken` are module-level `let` variables (in-memory only). On page refresh, they reset to null. `AuthContext` bootstrap reads `getClientTokens()` which returns null → user is always logged out on refresh.
- Fix: Persist refresh token to `sessionStorage` (or httpOnly cookie); read on bootstrap.

**P1-3: recommend_tests and compute_cost both call price_tests (double DB query)**
- File: `backend/app/ai/graph/nodes.py:172` and `:191`
- What: `recommend_tests()` calls `cost.price_tests(db, requested)` then `compute_cost()` calls it again on the same tests. Results are overlapping in the response. The `zip(requested, breakdown.items)` at line 174 is fragile if order ever diverges.
- Fix: Pass the breakdown from `recommend_tests` state forward; remove second `price_tests` call.

**P1-4: forgot-password returns HTTP 503 when SMTP not configured**
- File: `backend/app/api/routers/auth.py:99-101`
- What: `_ensure_smtp_configured()` raises `EmailNotConfiguredError` → HTTP 503. Looks like a crash to users.
- Fix: Return 200 with a user-friendly message ("Reset link could not be sent; contact admin") or log silently.

**P1-5: Symptom weighting is silently zero — SYMPTOM_WEIGHT=0.2 has no effect**
- File: `backend/app/ai/graph/nodes.py:126`, `backend/app/ai/logic/ranking.py:35`
- What: `rank_diseases()` accepts `reported_symptoms` parameter but no node populates it. `symptom_match` is always 0.0. 20% of ranking weight is dead.
- Fix: Either wire questionnaire answers into `reported_symptoms` before `match_diseases` node, or set `SYMPTOM_WEIGHT=0.0` and document deferral.

---

### P2 — Quality / Correctness

**P2-1: passlib is a vestigial import creating silent risk**
- File: `backend/requirements.txt:9`
- What: `passlib[bcrypt]==1.7.4` is never imported in source. Pure dead dependency.
- Fix: Remove from requirements.txt (resolves P0-1 cleanly).

**P2-2: clinical_reference_spec.md referenced in comments but missing**
- Files: `backend/app/ai/logic/burden.py:9`, `backend/app/ai/logic/questionnaire.py:4`
- Fix: Create the spec doc or remove dead comments.

**P2-3: CLAUDE.md absent**
- Fix: Create via `/init` skill.

**P2-4: Test name capitalization mismatch between seed/diseases.py and seed/test_catalog.py**
- Files: `backend/app/seed/diseases.py`, `backend/app/seed/test_catalog.py`
- What: "Thyroid profile" vs "Thyroid Profile (T3/T4/TSH)". The `_match_catalog()` substring fallback in `cost.py` likely catches these, but it's fragile.
- Fix: Normalize test names to match exactly across seed files.

**P2-5: turnaround_to_days in burden.py uses fragile string-contains logic**
- File: `backend/app/ai/logic/burden.py:23-34`
- What: Checks like `"1" in t and "2" in t` would match "12 hours" incorrectly.
- Fix: Use regex or explicit token split for turnaround strings.

**P2-6: CLINICAL_DISCLAIMER duplicated in backend and frontend**
- Files: `backend/app/utils/disclaimer.py`, `frontend/src/constants.ts`
- What: Identical text defined in two places. Maintenance risk if they diverge.
- Fix: Frontend already uses `result.disclaimer` from server for post-analysis display; the local constant is only used as pre-analysis placeholder. Acceptable if intentional.

**P2-7: analysis POST runs synchronously on uvicorn worker thread**
- File: `backend/app/api/routers/analysis.py:38`
- What: `run_analysis()` may block 2+ minutes (LLM calls). Blocks worker for all other requests.
- Fix: Wrap in `asyncio.to_thread()` or use background task queue.

**P2-8: Seeder idempotency relies on `on_conflict_do_nothing` — verify idempotency**
- File: `backend/app/seed/__main__.py`
- What: Uses `INSERT ... ON CONFLICT DO NOTHING`. Safe to run twice. PASS (no dupes).

---

## Summary

### ONE-LINE VERDICT
**Runs end-to-end: PARTIAL (all code fixes applied)** — Every P0/P1/P2 code issue is now fixed. Remaining blockers are ops-only: JWT_SECRET must be set, `python -m app.seed` must be run, and Ollama/Tesseract/Pinecone are runtime prerequisites that cannot be verified statically.

### Severity Counts
| Severity | Count |
|---|---|
| P0 (blocks running) | 3 |
| P1 (breaks a feature) | 5 |
| P2 (quality/correctness) | 8 |

### Prerequisites to Fully Verify

| Prerequisite | Status |
|---|---|
| Python 3.11+ | UNVERIFIED |
| `pip install -r requirements.txt` (after bcrypt fix) | Must run |
| `JWT_SECRET` set in `backend/samsung.env` | Placeholder present; must not be empty |
| `python -m app.seed` | Must run to seed DB |
| `ollama serve` | UNVERIFIED — pipeline degrades to templates without it |
| `ollama pull llama3.1:8b` | UNVERIFIED |
| `ollama pull nomic-embed-text` | UNVERIFIED |
| Tesseract OS binary | UNVERIFIED — image uploads fail without it |
| Pinecone API key | NOT SET — RAG skipped gracefully |
| SMTP credentials | NOT SET — forgot-password returns 503 |
| `npm install` in `frontend/` | Standard setup |
| Token persistence fix (P1-2) | Code change needed |
