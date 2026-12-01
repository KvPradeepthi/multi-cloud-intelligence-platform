# API Documentation — Multi-Cloud Intelligence Platform

## Base URL

- **Local Development:** `http://localhost:5000`
- **Authentication:** `Authorization: Bearer <access_token>`

---

## Health & Metadata

- `GET /health` — Service health status and version
- `GET /api/v1/info` — Available API v1 endpoint map

---

## Authentication (`/api/v1/auth`)

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/v1/auth/login` | Authenticate user and receive `access_token` + `refresh_token` |
| `POST` | `/api/v1/auth/refresh` | Refresh an expired/expiring JWT token |
| `POST` | `/api/v1/auth/register` | Register a new user (when enabled) |

---

## Cloud Resources (`/api/v1/resources`)

All resource routes require `@require_jwt` and `@require_permission("resource:read")`.

| Method | Endpoint | Query Parameters | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v1/resources/ec2` | `region`, `state`, `page`, `page_size` | Paginated EC2 inventory & cost estimates |
| `GET` | `/api/v1/resources/rds` | `region`, `engine`, `page`, `page_size` | Paginated RDS database instances |
| `GET` | `/api/v1/resources/lambda` | `region`, `page`, `page_size` | Paginated Lambda functions + CloudWatch stats |
| `GET` | `/api/v1/resources/s3` | `page`, `page_size` | Paginated S3 buckets & security posture |

---

## Activity & Security (`/api/v1/activity`, `/api/v1/security`)

| Method | Endpoint | Permission | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v1/activity/cloudtrail` | `audit:read` | CloudTrail lookup events (`days` 1–90, `event_source`, `username`, `event_name`) |
| `GET` | `/api/v1/security/findings` | `security:read` | AWS Security Hub findings (`severity`, `status`, `resource_type`, `region`) |

---

## AI Advisor (`/api/v1/ai`)

| Method | Endpoint | Permission | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/ai/query` | `ai:query` | Single-turn natural language infrastructure query (`{ question, context }`) |
| `POST` | `/api/v1/ai/chat` | `ai:query` | Multi-turn conversation (`{ message, conversation_history, session_id }`) |
| `GET` | `/api/v1/ai/usage` | `ai:query` | AI token & cost usage summary |

---

## Frontend Service Modules (`src/lib/api/`)

- `src/lib/api/accounts.ts`: `fetchAccounts`, `addAccount`, `deleteAccount`, `syncAccount`
- `src/lib/api/costs.ts`: `fetchCostData`, `fetchCostTrends`
- `src/lib/api/security.ts`: `fetchSecurityData`, `getSecurityFindings`, `updateFindingStatus`, `runSecurityScan`
- `src/lib/api/activity.ts`: `fetchActivityLog`, `logActivity`
- `src/lib/api/budgets.ts`: `fetchBudgets`, `getBudgets`, `fetchBudgetAlerts`, `createBudget`, `updateBudget`, `deleteBudget`, `acknowledgeAlert`
- `src/lib/api/team.ts`: `fetchTeamData`, `inviteMember`, `removeMember`, `cancelInvitation`, `resendInvitation`
- `src/lib/api/ai.ts`: `queryAIChat`, `getAIUsageStats`
