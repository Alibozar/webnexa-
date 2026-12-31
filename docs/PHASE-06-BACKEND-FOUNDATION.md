# PHASE 06 — WEBNEXA BACKEND FOUNDATION & LEAD API

**Status:** Initial API scaffold committed; runtime verification pending  
**Date:** 2026-12-31  
**Repository:** Alibozar/webnexa- · branch: main

## 1. Existing backend audit

The repository already contained isolated finance/journal/outbox helper modules and phase-specific tests. Those modules were not overwritten. The new WEBNEXA application entrypoint, configuration, lead domain and API routes were added alongside them under `backend/app`. This is a foundation, not evidence that the earlier finance/outbox code forms a complete operational backend.

## 2. Technology decisions

- FastAPI for HTTP API and OpenAPI contract.
- Pydantic v2 for request/response validation.
- SQLAlchemy 2 async ORM.
- PostgreSQL with asyncpg driver.
- Alembic for versioned schema migrations.
- Environment-based configuration via pydantic-settings.

FastAPI's official guidance recommends pinning the framework version known to work with the application and testing before upgrades. The current official release notes list FastAPI 0.168.4; dependencies are version-bounded in requirements. References: https://fastapi.tiangolo.com/deployment/versions/ and https://fastapi.tiangolo.com/release-notes/

## 3. Added backend structure

```text
backend/
  .env.example
  requirements.txt
  requirements-dev.txt
  alembic.ini
  app/
    main.py
    db.py
    core/config.py
    models/lead.py
    schemas/lead.py
    api/routes/health.py
    api/routes/leads.py
  migrations/
    env.py
    versions/0001_create_leads.py
  tests/test_lead_schema.py
```

## 4. Initial API contract

### GET /api/v1/health
Returns a liveness response `{"status":"ok"}`. This endpoint does not check PostgreSQL readiness.

### POST /api/v1/leads
Accepts a public website enquiry. Required fields: name, contact, consent. Optional: service, brief. Locale is limited to `uz`, `ru`, `en`. The endpoint records the consent timestamp, source `website`, status `new`, and creation timestamp.

Example request:

```json
{
  "name": "Ali Valiyev",
  "contact": "+998901234567",
  "service": "Corporate website",
  "brief": "Need a company website in three languages",
  "preferred_locale": "uz",
  "consent": true
}
```

Response contains the lead UUID, name, contact, service, preferred locale, status and creation timestamp. It does not return the full brief or consent timestamp.

## 5. Database baseline

Initial `leads` table fields:
- UUID primary key
- name and contact
- optional service and brief
- preferred locale
- source and lead status
- consent timestamp
- creation timestamp

Alembic migration `0001_create_leads` creates this table and a creation-time index. The migration has not been applied to any database. Do not run against production.

## 6. Security and privacy boundary

- No admin login or RBAC has been implemented yet.
- Public lead endpoint has no rate limiter, CAPTCHA, bot detection or abuse controls. It must not be exposed to the public internet until these are implemented at the application or trusted edge layer.
- CORS is allowlist-configured from environment settings; set exact production origins later.
- No secrets are committed; `.env.example` contains a local placeholder only.
- Consent is required and timestamped, but the final privacy notice, retention schedule, access/export/deletion workflow and legal review remain outstanding.
- Do not log request bodies or contact details.
- No payment card data is accepted or stored.

## 7. Verification status

GitHub file read-back confirms the scaffold files were committed. No Python dependencies were installed; no pytest run, static type check, migration, PostgreSQL connection, API server startup, OpenAPI validation, penetration test or browser-to-API test was performed. No passing test claim is made.

Before release, run from `backend/`:
- `python -m venv .venv`
- `pip install -r requirements-dev.txt`
- `pytest`
- `alembic upgrade head` against a disposable local/test database only
- `uvicorn app.main:app --reload`
- Verify `/docs`, `/api/v1/health` and `POST /api/v1/leads`
- Add integration tests for PostgreSQL transaction rollback and concurrent submissions.

## 8. Not included

Authentication, refresh-token lifecycle, password reset, RBAC, CRM administration, finance ledger integration, background workers, Telegram/email, Payme/Click, production monitoring, backup/restore, deployment and production database operations.

## 9. Acceptance checklist

- [x] FastAPI application entrypoint added.
- [x] Environment-driven settings and example file added.
- [x] Async SQLAlchemy PostgreSQL connection layer added.
- [x] Lead model, request/response schemas and API route added.
- [x] Initial Alembic migration added.
- [x] Schema validation tests added.
- [x] Public endpoint limitations documented.
- [ ] Dependencies installed and tests run.
- [ ] Migration validated against disposable PostgreSQL.
- [ ] Rate limiting and bot protection implemented.
- [ ] Authentication and RBAC implemented in the next CRM/security phase.

## 10. Next phase

**Phase 07 — Authentication, team access and RBAC:** define user lifecycle, secure password hashing, login/session strategy, role and permission model, audit events, recovery controls and admin API boundaries. No real employee accounts or production credentials will be created in this phase.
