# WEBNEXA API foundation

FastAPI backend scaffold for the WEBNEXA public site, CRM, finance and client portal.

## Local setup
1. Use Python 3.11+.
2. Create a virtual environment and install `pip install -r requirements-dev.txt`.
3. Copy `.env.example` to `.env`, set a local PostgreSQL URL and generate JWT_SECRET_KEY with `openssl rand -hex 32`.
4. Apply migrations: `alembic upgrade head` from the `backend` directory.
5. Start: `uvicorn app.main:app --reload` from the `backend` directory.

## Authentication and security
- Passwords use Argon2; JWT access tokens use HS256 and expire after 30 minutes by default.
- Refresh-token rotation, password reset, MFA, login rate limiting, account lockout, session revocation and persistent general audit events are not implemented.
- Public lead intake has no rate limiter, CAPTCHA, bot detection, request-size limit or abuse monitoring. Do not expose publicly until added.
- No production database has been created or migrated. Never commit a real .env or credentials.
- Tests, migrations, database connection and API runtime checks have not been executed in this implementation environment.

## Roles
- owner/admin: all defined permissions.
- manager: leads, projects, read-only finance.
- sales: leads and project read.
- developer: project access.
- accountant: finance and project read.
- client: isolated customer portal read/write permissions only.

## CRM, project and finance
- CRM: `/api/v1/crm` — leads, clients, activities and dashboard.
- Projects: `/api/v1/projects` — projects and tasks.
- Finance: `/api/v1/finance` — quotes, invoices, manual payments and dashboard.
- Finance is operational billing only; no payment provider or statutory accounting ledger is connected.

## Contracts and delivery
- `POST/GET /api/v1/delivery/contracts`
- `PATCH /api/v1/delivery/contracts/{contract_id}/status`
- `POST/GET /api/v1/delivery/projects/{project_id}/orders`
- `PATCH /api/v1/delivery/orders/{order_id}/status`
- Contract acceptance is a manual internal record, not a cryptographic e-signature.

## Client portal (Phase 13)
- `POST /api/v1/portal/users` — owner/admin creates a portal login linked to a client record.
- `GET /api/v1/portal/me/projects` — list only projects belonging to the authenticated client.
- `GET /api/v1/portal/projects/{project_id}/orders`
- `GET /api/v1/portal/projects/{project_id}/contracts` — sent/accepted contracts only.
- `GET/POST /api/v1/portal/projects/{project_id}/comments`
- Portal project access is filtered by both project ID and the authenticated user's client ID. The client role has no staff finance, CRM or project-management permissions.
- Apply migration `0008_client_portal` as part of `alembic upgrade head`.

## Secure document metadata (Phase 14)
- `POST /api/v1/documents/projects/{project_id}` — staff creates project document metadata.
- `POST /api/v1/documents/{document_id}/versions` — staff registers an immutable version intent (declared MIME, size and SHA-256).
- `GET /api/v1/documents/projects/{project_id}` — authenticated client sees only available documents belonging to their own project.
- Apply migration `0009_document_management` as part of `alembic upgrade head`.
- This phase does not upload bytes, connect object storage, run malware scanning, or issue download URLs. Version intents remain `awaiting_storage`, so no files are exposed to clients. Declared metadata is untrusted until independently verified.
- Before enabling file exchange, implement private object storage, one-time upload authorization, content/magic-byte validation, malware quarantine/scanning, trusted scan worker, signed downloads, encryption and retention.
- Portal invitations, password reset, MFA, notification delivery and client-side frontend are not implemented.
