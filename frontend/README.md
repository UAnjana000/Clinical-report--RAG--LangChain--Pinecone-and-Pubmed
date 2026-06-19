# DeepCare Frontend

Vite + React + TypeScript dashboard for the DeepCare clinical decision-support API.

## Setup

```bash
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

| Variable | Default |
|----------|---------|
| `VITE_API_BASE_URL` | `http://localhost:8000` |

## Scripts

- `npm run dev` — dev server on port 5173
- `npm run build` — production build to `dist/`
- `npm run preview` — preview production build

## Pages

- `/login`, `/register` — auth
- `/dashboard` — overview cards, report history, trends summary
- `/upload` — report upload + questionnaire
- `/analysis` — conditions, tests, burden gauge, citations, disclaimer
- `/history` — report table + trend charts (Hb, HbA1c, TSH, cholesterol)
- `/settings` — profile update

## Auth

Access and refresh tokens are stored **in memory** (React context). On page refresh you must log in again. Production hardening: move refresh token to httpOnly secure cookies set by the backend — not implemented in this demo client.

## Theme

Black background with neon cyan accents (`#00FFFF`, `#00BFFF`, `#00E5FF`), glassmorphism cards, Framer Motion transitions, animated Recharts.

## Disclaimer

Persistent footer disclaimer on all authenticated pages; prominent disclaimer on the Analysis page. This is decision support, not a medical diagnosis.
