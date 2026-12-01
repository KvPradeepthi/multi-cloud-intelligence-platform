# Backend API — Multi-Cloud Intelligence Platform

Flask + SQLAlchemy + `boto3` + Anthropic Claude backend for cloud resource scanning, FinOps analytics, security auditing, and AI-assisted infrastructure queries.

## Directory Layout

```text
backend/
├── api.py                      # Main Flask + SocketIO application factory (v1 blueprints)
├── api_v2.py                   # Extended DB-backed Flask application entry point
├── config.py                   # Environment-based configuration & validation
├── config_saas.py              # Multi-tenant / distributed configuration
├── database.py                 # SQLAlchemy 2 engine & session management (PostgreSQL / SQLite)
├── db_models.py                # Cross-dialect SQLAlchemy ORM models
├── db_models_saas.py           # Multi-tenant SaaS ORM models
├── middleware.py               # JWT auth, Fernet credential encryption, RBAC, audit logging
├── middleware_v2.py            # DB-backed auth & in-memory rate limiting
├── models.py                   # Role/permission enums & response DTOs
├── schemas.py                  # Pydantic v2 request/response validation schemas
├── websocket_manager.py        # ConnectionManager & EventBroadcaster
├── cloud/
│   ├── provider_abstraction.py # BaseCloudProvider interface
│   └── aws_provider.py         # AWSProvider implementation with botocore retries
├── repositories/               # Repository pattern CRUD classes
├── routes/
│   ├── auth.py                 # /api/v1/auth/*
│   ├── aws_resources.py        # /api/v1/resources/* (EC2, RDS, Lambda, S3)
│   ├── activity_security.py    # /api/v1/activity/cloudtrail & /api/v1/security/findings
│   └── ai_routes.py            # /api/v1/ai/* (Claude query & chat)
├── services/                   # Cost engine, anomaly detection, GCP scanner, LLM router
└── tests/                      # pytest unit & integration tests
```

## Local Setup

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python api.py
```

### Environment Variables

See [`backend/.env.example`](./.env.example). Key variables:
- `FLASK_ENV`: `development` | `testing` | `production`
- `SECRET_KEY` & `JWT_SECRET_KEY`: Required >=32-char secrets in production
- `ENCRYPTION_KEY`: Fernet key (`python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`)
- `DATABASE_URL`: PostgreSQL URL in production, or `sqlite:///:memory:` for testing
- `AWS_REGION`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` (or IAM Role)
- `ANTHROPIC_API_KEY`: Optional Claude API key for live AI queries

## Running Tests

From the repository root:

```bash
FLASK_ENV=testing DATABASE_URL=sqlite:///:memory: python -m pytest backend/tests -v
```
