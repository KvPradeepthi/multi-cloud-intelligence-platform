# Multi-Cloud Infrastructure Intelligence Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![React 18](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TypeScript-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Flask](https://img.shields.io/badge/Backend-Flask%20%2B%20SQLAlchemy-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![AWS SDK](https://img.shields.io/badge/Cloud-AWS%20%26%20GCP-FF9900?logo=amazonaws&logoColor=white)](https://aws.amazon.com/)

**Maintainer:** Veera Pradeepthi Kamichetty ([@KvPradeepthi](https://github.com/KvPradeepthi))  
**Repository:** [https://github.com/KvPradeepthi/multi-cloud-intelligence-platform](https://github.com/KvPradeepthi/multi-cloud-intelligence-platform)

---

## Overview

**Multi-Cloud Infrastructure Intelligence Platform** is a full-stack cloud operations, FinOps, and security observability platform built for DevOps engineers, cloud architects, and platform teams. It consolidates multi-region cloud resource discovery, cost optimization, security posture auditing, activity tracking, and AI-assisted infrastructure analysis into a unified web application.

### What Problem It Solves

Cloud teams often switch across multiple AWS consoles, billing explorers, audit logs, and spreadsheets to answer basic operational questions:
- *Which compute or storage resources are idle, untagged, or driving unexpected spend?*
- *Are any S3 buckets, IAM roles, or security groups exposed or non-compliant?*
- *What changed in the environment before a cost spike or configuration drift occurred?*

This platform provides a single control plane with an offline-capable demo mode for exploration and a Flask + `boto3` + Anthropic/OpenAI backend for live cloud inspection.

---

## Key Features

### Cloud Resource Discovery & Observability
- Multi-region AWS inventory across **EC2**, **RDS**, **S3**, and **Lambda** (`boto3` SDK integration with retry/timeout policies)
- GCP Compute Engine & storage scanner module (`backend/services/gcp_scanner.py`)
- Multi-cloud provider abstraction layer (`backend/cloud/provider_abstraction.py` & `aws_provider.py`)
- Interactive Resource Map, Dependency Graph, Drift Detection, and Tagging Compliance views

### FinOps & Cost Intelligence
- Cost breakdown by service, region, and account with interactive Recharts visualizations
- Budget threshold configuration and alert tracking
- Cost forecasting, anomaly detection (`backend/services/anomaly_detector.py`), and cloud waterfall views
- Printable HTML and downloadable PDF/CSV executive cost reports

### Security, Compliance & Governance
- AWS Security Hub findings viewer and CloudTrail event auditing
- IAM Policy Explainer and Role-Based Access Control (RBAC) views
- JWT authentication (`PyJWT` + `bcrypt`), Fernet credential encryption (`cryptography`), and request rate limiting
- Security headers (`X-Frame-Options`, `X-Content-Type-Options`, `Strict-Transport-Security`, `Referrer-Policy`)

### AI-Powered Cloud Assistant
- Natural language cloud queries and multi-turn chat sidebar backed by **Anthropic Claude** (`backend/routes/ai_routes.py`, `backend/services/llm_provider.py`)
- Automatic offline demo fallback responses when `ANTHROPIC_API_KEY` or backend connectivity is unavailable

---

## Architecture

```text
┌──────────────────────────────────────────────────────────────────────┐
│                         Client Browser (SPA)                         │
│   React 18 • TypeScript • Vite 6 • Tailwind CSS • Recharts • RQ      │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ HTTPS / REST (/api/v1/*) & WS
                                   ▼
┌──────────────────────────────────────────────────────────────────────┐
│                       Flask API Server (backend/)                    │
│  • JWT Auth & RBAC Middleware (middleware.py, routes/auth.py)        │
│  • AWS & GCP Scanners (aws_resources.py, gcp_scanner.py)             │
│  • FinOps & Anomaly Engines (cost_engine.py, anomaly_detector.py)    │
│  • AI Query & LLM Router (ai_routes.py, llm_provider.py)             │
│  • SQLAlchemy Repositories (db_models.py, repositories/)             │
└───────┬──────────────────────────┬───────────────────────┬───────────┘
        │                          │                       │
        ▼                          ▼                       ▼
┌───────────────┐        ┌──────────────────┐    ┌─────────────────────┐
│   AWS Cloud   │        │    GCP / AI      │    │ PostgreSQL / SQLite │
│ EC2, RDS, S3, │        │ Compute Engine,  │    │  & Optional Redis   │
│ Lambda, IAM,  │        │ Anthropic Claude │    │  (Caching / Audit)  │
│ Cost Explorer │        │   / OpenAI API   │    │                     │
└───────────────┘        └──────────────────┘    └─────────────────────┘
```

For full architectural details, data flows, and RBAC design, see [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 18, TypeScript, Vite 6, Tailwind CSS 4, Radix UI / shadcn/ui, Recharts, TanStack Query, React Router 7, Zod, Vitest |
| **Backend** | Python 3.11+, Flask, Flask-CORS, Flask-SocketIO, SQLAlchemy 2, PyJWT, bcrypt, cryptography, Pydantic v2, pytest |
| **Cloud & AI** | AWS SDK (`boto3` / `botocore` + `@aws-sdk/client-*`), Google API Python Client, Anthropic SDK |
| **DevOps** | Docker, Docker Compose, Nginx, GitHub Actions CI/CD, Vercel config |

---

## Getting Started

### Prerequisites

- **Node.js** 20+ and **npm** 9+
- **Python** 3.11+ and `pip`
- *(Optional)* AWS IAM credentials (read-only recommended) and an `ANTHROPIC_API_KEY` for live cloud/AI calls

### 1. Clone the Repository

```bash
git clone https://github.com/KvPradeepthi/multi-cloud-intelligence-platform.git
cd multi-cloud-intelligence-platform
```

### 2. Frontend Setup

```bash
npm install --legacy-peer-deps
cp .env.example .env.local
npm run dev
```

The frontend runs at `http://localhost:5173`. By default (`VITE_DEMO_MODE=true` or without Supabase configured), the UI operates in demo mode so you can explore all dashboards offline.

### 3. Backend Setup

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python api.py
```

The Flask API starts on `http://localhost:5000` (health check: `GET /health`).

> **Note:** On Windows, you can also run `start-local-dev.bat` or `node start-app.js` from the repository root.

---

## Cloud Credentials & Security Configuration

1. **AWS Credentials**: Configure `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_REGION` in `backend/.env`, or attach an IAM Role in hosted AWS environments. Follow least-privilege read-only IAM policies documented in [docs/AWS_INTEGRATION.md](./docs/AWS_INTEGRATION.md).
2. **Production Secrets**: In `FLASK_ENV=production`, `SecurityConfig.init_app` enforces a >=32-character `JWT_SECRET_KEY` and an explicit `ENCRYPTION_KEY` (Fernet key). Demo users in `backend/routes/auth.py` are disabled in production by default (`ENABLE_DEMO_AUTH=false`).
3. **Never commit `.env` files or real credentials.**

---

## Testing & Verification

### Frontend

```bash
npm run typecheck      # TypeScript compiler check
npm run build          # Vite production bundle
npm run test:run       # Vitest test suite
```

### Backend

```bash
# Run unit & repository tests using in-memory SQLite
FLASK_ENV=testing DATABASE_URL=sqlite:///:memory: python -m pytest backend/tests -v
```

> Live AWS integration tests (`@pytest.mark.integration` in `backend/tests/test_aws_services.py`) are skipped unless valid AWS credentials are provided in your environment.

---

## Deployment

- **Docker Compose (Full Stack + Nginx)**:
  ```bash
  # Provide required secrets (SECRET_KEY, JWT_SECRET_KEY, ENCRYPTION_KEY) in environment or .env
  docker compose -f docker-compose.prod.yml up --build -d
  ```
- **Frontend (Vercel)** & **CI/CD (GitHub Actions)**: See [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md).

---

## Documentation Index

| Document | Description |
| --- | --- |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | System architecture, database schema, RBAC, and provider abstraction |
| [docs/SETUP.md](./docs/SETUP.md) | Detailed local setup and environment variable reference |
| [docs/API.md](./docs/API.md) | Backend REST API and frontend service module documentation |
| [docs/AWS_INTEGRATION.md](./docs/AWS_INTEGRATION.md) | IAM permissions, AWS services integrated, and credential best practices |
| [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) | Docker, Vercel, backend hosting, and GitHub Actions CI/CD guide |
| [docs/CONTRIBUTING.md](./docs/CONTRIBUTING.md) | Contribution workflow and coding standards |
| [backend/README.md](./backend/README.md) | Backend service layout, modules, and configuration |
| [CHANGELOG.md](./CHANGELOG.md) | Release and maintenance history |
| [ATTRIBUTIONS.md](./ATTRIBUTIONS.md) | Maintainer, original contributor, and third-party open-source credits |

---

## License & Attribution

Licensed under the **MIT License** — see [LICENSE](./LICENSE) and [ATTRIBUTIONS.md](./ATTRIBUTIONS.md).  
Maintained by **Veera Pradeepthi Kamichetty** ([github.com/KvPradeepthi](https://github.com/KvPradeepthi)).
