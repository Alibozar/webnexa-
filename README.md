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
- Email verification and Telegram deep-link challenge flows use expiring single-use tokens; Telegram webhook validates its secret header.
- Outbound delivery dispatcher requires explicit opt-in and verified destinations. A PostgreSQL SKIP LOCKED worker is available as a separate process. Production supervision, alerts, operator audit trail and abuse rate limits remain outstanding.

## Contact form and personal data
- The public contact form submits lead details to the Next.js API route, which validates the request and forwards it to the FastAPI lead endpoint.
- The backend persists accepted lead submissions in the configured database, including a consent timestamp.
- Do not enable public production submissions until the privacy notice, data-controller details, retention/deletion procedure, lawful basis, cross-border processing and applicable Uzbekistan personal-data requirements have been reviewed and approved.
- No production database, payment gateway, email/Telegram account or object storage is connected by this repository.

## Local development
Requires Node.js 20.9+ for frontend and Python dependencies listed in backend/requirements.txt for API. Install dependencies and configure backend/.env from backend/.env.example before local use.

## Important limitations
- Legal contract templates and signature provider remain outstanding.
- Document version metadata exists, but a production object-storage integration is not connected.
- Telegram webhook registration is not performed by this repository.
- Existing finance ledger/outbox modules are preserved but not yet integrated into the WEBNEXA finance routes.
- Notification worker supervision, alerting, operator audit trail, abuse rate limits and comprehensive automated tests remain outstanding.
- Prices are provisional and require owner approval; portfolio items are demo concepts.
- Do not deploy, purchase domains/hosting or connect production services without separate approval.

## Verification
Tests, database migrations and runtime flows must be run in a configured environment before release. GitHub-only changes do not imply runtime verification.
