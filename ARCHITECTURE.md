# System Architecture — Multi-Cloud Infrastructure Intelligence Platform

**Maintainer:** Veera Pradeepthi Kamichetty ([github.com/KvPradeepthi](https://github.com/KvPradeepthi))

## Overview

The Multi-Cloud Infrastructure Intelligence Platform follows a decoupled client-server architecture separating a React/TypeScript Single Page Application (SPA) from a modular Flask REST & WebSocket API backend.

---

## High-Level Architecture

```text
┌────────────────────────────────────────────────────────────────────┐
│                    Presentation Layer (src/)                       │
│  React 18 • TypeScript • Vite 6 • Radix UI • Recharts • RQ         │
│  ├─ Pages: Dashboard, AWS/GCP Resources, Costs, Security, AI Chat  │
│  ├─ Auth & Demo Fallback (auth-context.tsx, auth-service.ts)       │
│  └─ Typed API & AWS Client Layer (src/lib/api/, src/lib/aws/)      │
└───────────────────────────────┬────────────────────────────────────┘
                                │ HTTPS (JSON) / Socket.IO
                                ▼
┌────────────────────────────────────────────────────────────────────┐
│                    Application Layer (backend/)                    │
│  Flask • Flask-CORS • Flask-SocketIO • SQLAlchemy 2                │
│  ├─ Entry Points: api.py (v1 blueprints), api_v2.py (DB-backed)    │
│  ├─ Middleware: JWT validation, RBAC decorators, rate limiting     │
│  ├─ Cloud Abstraction: cloud/provider_abstraction.py, aws_provider │
│  ├─ Domain Services: cost_engine, anomaly_detector, llm_provider   │
│  └─ Persistence: db_models.py + repositories/ (PostgreSQL/SQLite)  │
└───────────────────────────────┬────────────────────────────────────┘
                                │
          ┌─────────────────────┼─────────────────────┐
          ▼                     ▼                     ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│    AWS Cloud     │  │   GCP / LLMs     │  │   Data Stores    │
│ boto3 + botocore │  │ Google API Client│  │ PostgreSQL (Prod)│
│ EC2, RDS, S3,    │  │ Anthropic Claude │  │ SQLite (Testing) │
│ Lambda, IAM, CE, │  │ OpenAI (optional)│  │ Redis (optional) │
│ CloudTrail, SH   │  │                  │  │                  │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

---

## Backend Component Design

### 1. Application Factory (`backend/api.py`)
- Exposes `create_app(config_name)` and module-level `app, socketio` for Gunicorn (`gunicorn api:app`) and test suites.
- Registers versioned blueprints:
  - `/api/v1/auth` (`routes/auth.py`)
  - `/api/v1/resources` (`routes/aws_resources.py`)
  - `/api/v1/activity` and `/api/v1/security` (`routes/activity_security.py`)
  - `/api/v1/ai` (`routes/ai_routes.py`)
- Injects correlation IDs (`X-Correlation-ID`), response timing (`X-Response-Time-MS`), and strict HTTP security headers (`X-Frame-Options`, `X-Content-Type-Options`, `Strict-Transport-Security`, `Content-Security-Policy`).

### 2. Security, Auth & RBAC (`backend/middleware.py`, `backend/models.py`)
- **JWT Authentication**: HS256-signed access and refresh tokens via `JWTManager`.
- **Production Guardrails**: `SecurityConfig.init_app(app)` rejects insecure default secrets and missing `ENCRYPTION_KEY` when `FLASK_ENV=production`.
- **RBAC Enforcement**: `@require_jwt`, `@require_permission(...)`, and `@require_role(...)` validate active claims on Flask's `g` context across `admin`, `editor`, and `viewer` roles.
- **Credential Encryption**: `CredentialManager` encrypts/decrypts cloud credentials at rest using `cryptography.fernet.Fernet`.

### 3. Multi-Cloud Provider Abstraction (`backend/cloud/`)
- `BaseCloudProvider` defines a consistent contract (`authenticate`, `list_resources`, `get_resource`, `get_resource_metrics`, `get_cost_data`, `get_security_findings`, `get_audit_logs`, `health_check`).
- `AWSProvider` (`backend/cloud/aws_provider.py`) implements the interface using `botocore.config.Config` with standard retries (`max_attempts=3`) and connect/read timeouts.
- Experimental GCP and Azure provider stubs live in `backend/experimental/`.

### 4. Persistence & Repositories (`backend/db_models.py`, `backend/repositories/`)
- Cross-dialect SQLAlchemy 2 models (`User`, `Session`, `CloudAccount`, `Resource`, `Anomaly`, `Alert`, `CostSnapshot`, `AIConversation`, `AIMessage`, `AuditLog`, `Recommendation`, `SecurityFinding`) using `Uuid` and `JSON().with_variant(JSONB(), "postgresql")`.
- Repository pattern (`BaseRepository[T]` and domain repositories) isolates query logic and supports in-memory SQLite for automated testing and PostgreSQL with `QueuePool` in production.

### 5. Domain Services (`backend/services/`)
- `aws_service.py`: Cached, paginated `AWSServiceClient` (aliased as `AWSService`) for EC2, RDS, S3, Lambda, Security Hub, CloudTrail, and Cost Explorer.
- `cost_engine.py`: Multi-cloud cost aggregation (`AWS`, `GCP`, `Claude AI`) with demo fallback.
- `anomaly_detector.py` & `cost_forecasting.py`: Statistical spend anomaly detection and trend projection.
- `llm_provider.py` & `nl_query_engine.py`: Multi-LLM router and natural-language infrastructure query parser.
- `infrastructure_aggregator.py`: Builds compact infrastructure context summaries for AI queries from repository data.

---

## Frontend Architecture (`src/`)

- **Routing (`src/app/routes.tsx`)**: Lazy-loaded page modules wrapped in `Suspense` and `ProtectedRoute` for `/app/*` routes.
- **State & Data Fetching**: React Query (`@tanstack/react-query`) + domain API modules in `src/lib/api/` and custom hooks in `src/lib/hooks/` and `src/hooks/`.
- **Demo Mode Fallback**: When Supabase/backend credentials are not configured (`isDemoMode` in `src/lib/supabase.ts`), API modules return structured realistic sample datasets so UI workflows remain testable locally.
- **AWS Browser Credentials (`src/lib/aws/credentials.ts`)**: Stores session credentials in `sessionStorage` by default (with opt-in `localStorage` persistence).

---

## Deployment Topologies

1. **Local Development**: Vite dev server (`:5173`) + Flask dev server (`:5000`).
2. **Containerized Production (`docker-compose.prod.yml`)**: Nginx reverse proxy (`:80`) routing `/api/*` and `/health` to Gunicorn/Flask (`:5000`) and `/` to an Nginx-served Vite static build (`:3000`).
3. **Managed PaaS**: Frontend on Vercel (`vercel.json` SPA rewrites + security headers) and backend on any Python WSGI/ASGI host with environment secrets.
