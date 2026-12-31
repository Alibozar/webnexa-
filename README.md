# WEBNEXA frontend and backend foundation

WEBNEXA is a trilingual web-studio platform and internal operations system.

## Frontend
- Next.js App Router, React, TypeScript and Tailwind CSS v4
- Locales: /uz, /ru, /en
- Public pages: services, pricing, portfolio and contact

## Backend
- FastAPI, SQLAlchemy 2 async, PostgreSQL, Alembic
- Lead intake, authentication/RBAC, CRM, projects, finance/billing, contracts, delivery, client portal, document metadata and notifications.
- Notification preferences support in-app, email and Telegram opt-in flags plus Uzbek/Russian/English locale.
- Email verification and Telegram deep-link challenge flows are implemented with expiring single-use tokens; Telegram webhook validates its secret header.
- Outbound delivery dispatcher requires explicit opt-in and verified destinations. A PostgreSQL SKIP LOCKED worker is available as a separate process. Owner/admin-only notification operations endpoints provide status counts, a paginated dead-letter view and conditional requeue; no message or recipient details are exposed in those operations views. Production supervision, alerts, operator audit trail and abuse rate limits remain outstanding.

## Local development
Requires Node.js 20.9+ for frontend and Python dependencies listed in backend/requirements.txt for API. Install dependencies and configure backend/.env from backend/.env.example before local use.

## Important limitations
- Contact form is intentionally non-submitting and does not store personal data.
- No production database, payment gateway, email/Telegram account or object storage is connected.
- Telegram webhook registration is not performed by this repository change.
- Existing finance ledger/outbox modules are preserved but not yet integrated into the WEBNEXA finance routes.
- Legal contract templates, signature provider, notification worker supervision and comprehensive automated tests remain outstanding.
- Prices are provisional and require owner approval; portfolio items are demo concepts.
- Do not deploy, purchase domains/hosting or connect production services without separate approval.

## Verification
Tests, database migrations and runtime flows must be run in a configured environment before release. GitHub-only changes do not imply runtime verification.
