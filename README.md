# WEBNEXA — Enterprise Website & CRM

This repository contains the WEBNEXA project package through Phase 13.

## Project package

The complete source is available in [`webnexa-enterprise-phase13/`](./webnexa-enterprise-phase13/).
To run the application, follow the setup instructions in that directory's README.

The original archive is also available here:

- [WEBNEXA Enterprise Accounting, Tax & Payroll — Phase 13 ZIP](./WEBNEXA-Enterprise-Accounting-Tax-Payroll-Phase13(1).zip)

The archive contains the application source, backend, database migrations, tests, Docker Compose configuration, and phase documentation. It intentionally excludes local Python caches and the local SQLite test database.

## Implemented scope

- Website foundation (Next.js, TypeScript, Tailwind CSS)
- FastAPI backend and lead capture
- Admin authentication and CMS
- Security baseline, role-based access control, audit logging, and migrations
- Staff accounts
- CRM, sales, projects, and tasks
- Commercial finance: quotes, contracts, invoices, payments, and expenses
- PDF/CSV document exports
- Operations workflow and notification outbox
- Analytics and KPI reporting
- Accounting tax rules and payroll calculations

## Local development

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Frontend

```bash
npm install
npm run dev
```

Review the environment examples before running. Never commit real credentials, production database files, or secret keys.

## Validation notes

Phase 13 backend tests: 23 passed. Python compilation and Alembic migration upgrade were also checked against a disposable SQLite database. The frontend production build and browser-level validation have not yet been completed.

## Deployment status

This repository upload does not deploy the application. No production server, domain, hosting, or live database has been changed.
