# Deployment Guide

## 1. Docker Compose (Full Stack + Nginx)

The repository includes `Dockerfile.backend`, `Dockerfile.frontend`, `nginx.conf`, and `docker-compose.prod.yml`.

### Required Production Environment Variables

Export or place in a `.env` file alongside `docker-compose.prod.yml`:

```bash
SECRET_KEY=<generate-64-hex-chars>
JWT_SECRET_KEY=<generate-64-hex-chars>
ENCRYPTION_KEY=<generate-fernet-key>
# Optional integrations:
ANTHROPIC_API_KEY=
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=us-east-1
```

Generate keys with Python:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### Build & Launch

```bash
docker compose -f docker-compose.prod.yml up --build -d
```

Services:
- `nginx`: Reverse proxy on port `80` (`/api/*` & `/health` -> backend, `/` -> frontend)
- `backend`: Gunicorn + Flask (`api:app`) on port `5000`
- `frontend`: Nginx serving the Vite production `dist/` bundle on port `3000`

---

## 2. Frontend Deployment on Vercel

`vercel.json` is preconfigured for Vite SPA routing and security headers (`X-Content-Type-Options`, `X-Frame-Options`, `X-XSS-Protection`, `Referrer-Policy`).

1. Import `https://github.com/KvPradeepthi/multi-cloud-intelligence-platform` in Vercel.
2. Set environment variables in Vercel Project Settings:
   - `VITE_API_URL=https://<your-backend-host>/api/v1`
   - `VITE_DEMO_MODE=false` (or `true` for standalone UI demo)
3. Deploy using `npm run build` (`dist/` output directory).

---

## 3. GitHub Actions CI/CD

Workflow file: [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)

The pipeline runs:
1. `lint-and-typecheck`: `npm run typecheck` (plus `npm run lint` if ESLint is configured)
2. `frontend-test`: `npm run test:run` and coverage generation
3. `backend-test`: `python -m pytest backend/tests -v` with SQLite in-memory DB
4. `build`: `npm run build` production bundle verification
5. `security`: `npm audit --omit=dev --audit-level=moderate`
6. `deploy` *(optional)*: Triggers Vercel deploy only when repository variable `ENABLE_VERCEL_DEPLOY=true` and `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` secrets are configured in `https://github.com/KvPradeepthi/multi-cloud-intelligence-platform/settings/secrets/actions`.
