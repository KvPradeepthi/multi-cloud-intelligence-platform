# Changelog

All notable changes to the **Multi-Cloud Infrastructure Intelligence Platform** are documented in this file.

## [2.1.0] - 2026-12-01 (Audit, Ownership & Hardening)

**Maintainer:** Veera Pradeepthi Kamichetty ([@KvPradeepthi](https://github.com/KvPradeepthi))

### Ownership & Documentation Consolidation
- Updated project ownership, maintainer attribution, repository links, and metadata to **Veera Pradeepthi Kamichetty** (`https://github.com/KvPradeepthi/multi-cloud-intelligence-platform`).
- Preserved MIT license and upstream attribution for original contributors and third-party libraries in `LICENSE` and `ATTRIBUTIONS.md`.
- Removed ~80 redundant AI session/completion dumps, empty placeholder files, and stray helper scripts; consolidated documentation into `README.md`, `ARCHITECTURE.md`, `backend/README.md`, and `docs/`.
- Removed fabricated production metrics, user counts, and non-existent live URLs from README and landing page.

### Security & Configuration Hardening
- Added production secret validation in `backend/middleware.py` (`SecurityConfig.init_app`) and `backend/config.py` to reject insecure default `JWT_SECRET_KEY`, `SECRET_KEY`, and missing `ENCRYPTION_KEY` in `FLASK_ENV=production`.
- Gated demo user accounts in `backend/routes/auth.py` behind development/testing mode (`ENABLE_DEMO_AUTH`) instead of exposing hardcoded credentials in production.
- Fixed `require_permission` and `require_role` checks in `backend/middleware.py` (`getattr(g, 'user_id', None)` instead of `hasattr`) and hardened `audit_log` for anonymous/pre-auth routes.
- Updated `src/lib/aws/credentials.ts` to default to `sessionStorage` instead of persistent `localStorage`.
- Removed hardcoded `localhost` URL and `'demo-key'` header from `src/lib/api/ai.ts`.

### Bug Fixes & Engineering Improvements
- **Frontend**:
  - Fixed production build failure in `src/app/pages/security-audit-page.tsx` by exporting `getSecurityFindings` in `src/lib/api/security.ts` and wiring `Run Scan` and `Export Report` actions.
  - Fixed missing `getBudgets` export in `src/lib/api/budgets.ts`, unclosed `try` block in `src/lib/api/costs.ts`, and duplicate `getLambdaSummary` export in `src/lib/aws/lambda-service.ts`.
  - Restored live API loading, error banner, retry, refresh, and CSV export in `src/app/pages/activity-log-page.tsx`.
  - Added `typescript` and `@testing-library/dom` to `package.json` `devDependencies`.
- **Backend**:
  - Exposed module-level `app, socketio` in `backend/api.py`, registered `security_bp`, read `CORS_ORIGINS` from env, and aligned `/api/v1/info` and `/api/v1/scan` payloads.
  - Fixed SQLAlchemy 2.0 `text("SELECT 1")` and SQLite support in `backend/database.py`.
  - Fixed reserved `Resource.metadata` column name and cross-dialect `Uuid` / `JSONB` types in `backend/db_models.py` so repositories and `InfrastructureAggregator` work on both PostgreSQL and SQLite.
  - Fixed missing `timedelta` import in `backend/services/cost_engine.py`.
  - Standardized `AWSProvider` (`backend/cloud/aws_provider.py`), `AWSServiceClient` / `AWSService` (`backend/services/aws_service.py`), and `botocore.config.Config` retries/timeouts across AWS routes.
  - Unified `WebSocketMessage`, `ConnectionManager`, and `EventBroadcaster` interfaces in `backend/websocket_manager.py`.
- **DevOps**:
  - Fixed `Dockerfile.backend` and `backend/Dockerfile` (`api:app` entry point, Python stdlib healthchecks, Python 3.11 runtime).
  - Rewrote `Dockerfile.frontend` as a multi-stage Node 20 -> Nginx SPA container and cleaned up `docker-compose.prod.yml`.
  - Updated `.github/workflows/ci.yml` to run frontend typecheck/tests/build and backend `pytest`.

---

## [2.0.0] - 2026-05 (Prior Upstream Milestones)

*Original contributor milestones preserved in Git history (Mudassir Faaiz Mohammed & contributors).*
- Initial React 18 + Vite UI, AWS resource dashboard pages, Flask API blueprints, multi-cloud cost/anomaly services, and AI integration scaffolding.
