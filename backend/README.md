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

## Roles
- owner/admin: all defined permissions.
- manager: leads, projects, read-only finance and limited user visibility.
- sales: leads and project read.
- developer: project access.
- accountant: finance and project read.

## Security and verification
- Passwords use Argon2; JWT access tokens use HS256 and expire after 30 minutes by default.
- Refresh-token rotation, password reset, MFA, login rate limiting, account lockout, session revocation and persistent audit events are not implemented.
- Public lead intake has no rate limiter, CAPTCHA, bot detection, request-size limit or abuse monitoring. Do not expose publicly until added.
- No production database has been created or migrated. Never commit a real .env or credentials.
- Tests, migrations, database connection and API runtime checks have not been executed in this implementation environment. Re-run all checks in disposable infrastructure before deployment.

## CRM core
- GET /api/v1/crm/leads; PATCH /api/v1/crm/leads/{lead_id}
- GET/POST /api/v1/crm/clients
- POST/GET /api/v1/crm/activities
- GET /api/v1/crm/dashboard
- Client list currently uses shared LEADS_READ permission; dedicated client permissions and ownership isolation remain required before sensitive client data is used.

## Project management
- GET/POST /api/v1/projects; PATCH /api/v1/projects/{project_id}
- GET/POST /api/v1/projects/{project_id}/tasks
- PATCH /api/v1/projects/{project_id}/tasks/{task_id}
- Project statuses: planned, active, on_hold, completed, cancelled.
- Task statuses: todo, in_progress, blocked, done, cancelled.

## Finance and billing
- POST /api/v1/finance/quotes; PATCH /api/v1/finance/quotes/{quote_id}/status
- POST/GET /api/v1/finance/invoices
- POST /api/v1/finance/invoices/{invoice_id}/payments (optional Idempotency-Key)
- PATCH /api/v1/finance/invoices/{invoice_id}/cancel
- GET /api/v1/finance/dashboard
- Mutations are restricted to owner/admin/accountant. Payments are manually recorded; no provider or accounting ledger is connected. This is not statutory accounting software.

## Contracts and delivery (Phase 12)
- POST /api/v1/delivery/contracts — create a contract snapshot for a project.
- GET /api/v1/delivery/contracts — list contracts, optionally filtered by project/status.
- PATCH /api/v1/delivery/contracts/{contract_id}/status — send, accept, reject or expire a contract.
- POST /api/v1/delivery/projects/{project_id}/orders — create a work order.
- GET /api/v1/delivery/projects/{project_id}/orders — list project work orders.
- PATCH /api/v1/delivery/orders/{order_id}/status — advance a work order through its controlled lifecycle.
- Contract acceptance records a representative name and evidence reference supplied by an authorized staff member. It is not a cryptographic e-signature or identity verification.
- Contract body is stored as a snapshot. No version history, PDF generation, secure file storage/upload, customer portal or notifications are implemented.
- Apply migration `0007_contracts_work_orders` with `alembic upgrade head`.
- Contract templates require legal review under applicable Uzbekistan law before external use.
