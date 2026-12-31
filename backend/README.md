# WEBNEXA API foundation

FastAPI backend scaffold for the WEBNEXA public site and CRM foundation.

## Local setup
1. Use Python 3.11+.
2. Create a virtual environment and install `pip install -r requirements-dev.txt`.
3. Copy `.env.example` to `.env`, set a local PostgreSQL URL and generate JWT_SECRET_KEY with `openssl rand -hex 32`.
4. Apply migrations: `alembic upgrade head` from the `backend` directory.
5. Start: `uvicorn app.main:app --reload` from the `backend` directory.

## Initial endpoints
- `GET /api/v1/health` — liveness only; does not prove database readiness.
- `POST /api/v1/leads` — public consented lead intake.
- `POST /api/v1/auth/token` — username/password login, OAuth2 form body.
- `GET /api/v1/auth/me` — current authenticated profile.
- `POST /api/v1/auth/users` — owner-only team account creation.

## First owner account
After applying migrations, run `python -m scripts.create_owner` from backend with OWNER_USERNAME, OWNER_EMAIL, OWNER_FULL_NAME and OWNER_PASSWORD supplied as environment variables. Do not put the real password in shell history, source control or logs. The script refuses duplicate usernames/emails and does not expose a public registration route.

## Roles
- owner: all permissions and initial account owner.
- admin: all defined permissions.
- manager: leads, projects, read-only finance and limited user visibility.
- sales: leads and project read.
- developer: project access.
- accountant: finance and project read.

## Security and limitations
- Passwords use Argon2 via pwdlib; password hashing and verification run in a worker thread.
- JWT access tokens are signed with HS256 and expire after 30 minutes by default. Secret must be a random value of at least 32 characters.
- Login uses a dummy Argon2 hash for unknown usernames to reduce timing-based account enumeration.
- No refresh-token rotation, password reset, MFA, login rate limiting, account lockout, session revocation or audit event persistence is implemented yet.
- Public lead intake has no rate limiter, CAPTCHA, bot detection, request-size limit or abuse monitoring. Do not expose publicly until added.
- No production database has been created or migrated. Never commit a real .env or credentials.

## Verification
No dependencies were installed and no tests, migration, database connection or API runtime checks were executed in the recorded implementation phases. Re-run the full suite and migrations in a disposable PostgreSQL environment before deployment.

## CRM core
- GET /api/v1/crm/leads — list and filter leads; sales users see their assigned leads.
- PATCH /api/v1/crm/leads/{lead_id} — update pipeline status, assignee, client link, service or brief.
- GET /api/v1/crm/clients and POST /api/v1/crm/clients — client records.
- POST /api/v1/crm/activities — add a note, call, email, meeting or status-change note.
- GET /api/v1/crm/activities?lead_id=... or ?client_id=... — read activity timeline.
- GET /api/v1/crm/dashboard — CRM pipeline counts.
- Lead pipeline statuses: new, contacted, qualified, proposal, won, lost.
- Apply migration 0003_crm_core with alembic upgrade head before using CRM routes.

CRM privacy note: sales activity reads are limited to assigned leads; sales users cannot read client-level activities. Client list currently uses the shared LEADS_READ permission and requires a dedicated client permission and ownership model before sensitive customer records are used.

## Project management
- GET /api/v1/projects — list projects with optional status/owner filters.
- POST /api/v1/projects — manager-only project creation; requires an existing client. Optional lead linkage is accepted only for a won lead.
- PATCH /api/v1/projects/{project_id} — update project details/status; developers are scoped to their own projects and can update status only.
- GET /api/v1/projects/{project_id}/tasks — list project tasks.
- POST /api/v1/projects/{project_id}/tasks — create a task.
- PATCH /api/v1/projects/{project_id}/tasks/{task_id} — update task status, assignment or details.
- Project statuses: planned, active, on_hold, completed, cancelled.
- Task statuses: todo, in_progress, blocked, done, cancelled.
- Apply migration 0004_project_management with alembic upgrade head before using project routes.

## Finance and billing foundation
- POST /api/v1/finance/quotes — create a draft quote with line items and calculated totals.
- PATCH /api/v1/finance/quotes/{quote_id}/status — finance-manager transition: draft → sent → accepted/rejected; draft/sent may also be expired.
- POST /api/v1/finance/invoices — issue an invoice; linked quotes must be accepted and are atomically marked converted.
- GET /api/v1/finance/invoices — list invoices.
- POST /api/v1/finance/invoices/{invoice_id}/payments — manually record a payment; optional Idempotency-Key header supports safe replay.
- PATCH /api/v1/finance/invoices/{invoice_id}/cancel — cancel unpaid invoices only.
- GET /api/v1/finance/dashboard — operational invoice/payment totals using aggregate queries.
- Finance routes require finance-scoped permissions; mutations are restricted to owner/admin/accountant. Apply migration 0006_payment_idempotency before using Phase 11 features.
- Payments are manual records only; no payment provider or accounting ledger posting is connected. Do not treat this as statutory accounting software.
