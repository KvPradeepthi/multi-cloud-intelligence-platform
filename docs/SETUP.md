# Local Development Setup Guide

## Prerequisites

- **Node.js** 20+ and **npm** 9+
- **Python** 3.11+ and `pip`
- **Git**

## 1. Clone the Repository

```bash
git clone https://github.com/KvPradeepthi/multi-cloud-intelligence-platform.git
cd multi-cloud-intelligence-platform
```

## 2. Frontend Setup

```bash
npm install --legacy-peer-deps
cp .env.example .env.local
npm run dev
```

Visit `http://localhost:5173`.

### Frontend Environment Variables (`.env.local`)

| Variable | Default | Description |
| --- | --- | --- |
| `VITE_API_URL` | `http://localhost:5000/api/v1` | Backend REST API base URL |
| `VITE_DEMO_MODE` | `true` | Enable offline demo datasets when backend/Supabase are unavailable |
| `VITE_SUPABASE_URL` | *(empty)* | Optional Supabase project URL |
| `VITE_SUPABASE_ANON_KEY` | *(empty)* | Optional Supabase anonymous key |
| `VITE_AWS_REGION` | `us-east-1` | Default AWS region |

## 3. Backend Setup

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python api.py
```

The Flask API server runs on `http://localhost:5000`. Verify with `GET http://localhost:5000/health`.

### Backend Environment Variables (`backend/.env`)

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `FLASK_ENV` | Yes | `development` | `development` \| `testing` \| `production` |
| `SECRET_KEY` | Prod | *(dev fallback)* | Flask session secret |
| `JWT_SECRET_KEY` | Prod | *(dev fallback)* | >=32-char HS256 JWT signing key |
| `ENCRYPTION_KEY` | Prod | *(ephemeral dev)* | Fernet key for credential encryption |
| `ENABLE_DEMO_AUTH` | No | `true` in dev/test | Enables demo users (`admin@example.com`, etc.) |
| `DATABASE_URL` | No | `postgresql://...` | PostgreSQL DSN (or `sqlite:///:memory:` for tests) |
| `CORS_ORIGINS` | No | `http://localhost:5173,http://localhost:3000` | Allowed frontend origins |
| `AWS_REGION` | No | `us-east-1` | Default AWS region |
| `AWS_ACCESS_KEY_ID` | Optional | - | IAM access key (prefer IAM roles in production) |
| `AWS_SECRET_ACCESS_KEY` | Optional | - | IAM secret key |
| `ANTHROPIC_API_KEY` | Optional | - | Claude API key for live AI queries |

## 4. Common Commands

```bash
# Frontend
npm run typecheck
npm run build
npm run test:run

# Backend
FLASK_ENV=testing DATABASE_URL=sqlite:///:memory: python -m pytest backend/tests -v
```
