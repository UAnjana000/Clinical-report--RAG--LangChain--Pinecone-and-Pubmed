# DeepCare Frontend

Vite + React + TypeScript dashboard for the DeepCare clinical decision-support API.

## Setup

```bash
cd frontend
npm install
copy .env.example .env.local   # optional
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

| Route | Description |
|-------|-------------|
| `/login`, `/register` | Authentication |
| `/dashboard` | Overview cards, report history, trends summary |
| `/upload` | Report upload + questionnaire |
| `/analysis` | Conditions, tests, burden gauge, citations, disclaimer |
| `/history` | Report table + trend charts (Hb, HbA1c, TSH, cholesterol) |
| `/settings` | Profile update |

## Auth

Access and refresh tokens are stored in **sessionStorage** (via `setClientTokens` in `client.ts`). Sessions survive page refresh within the same browser tab. On 401, the Axios interceptor automatically refreshes tokens and retries the request.

## Theme

Black background with neon cyan accents (`#00FFFF`, `#00BFFF`, `#00E5FF`), glassmorphism cards, Framer Motion transitions, animated Recharts.

## Disclaimer

Persistent footer disclaimer on all authenticated pages; prominent disclaimer on the Analysis page. This is decision support, not a medical diagnosis.
