# WEBNEXA — Backend foundation status

## Implemented
- FastAPI application and OpenAPI docs.
- PostgreSQL-ready SQLAlchemy lead model.
- SQLite-compatible local test configuration.
- `POST /api/v1/leads` with Pydantic validation.
- Email/phone validation, honeypot and local in-memory request throttle.
- CORS allowlist from environment configuration.
- Health endpoint, Docker Compose PostgreSQL service and API tests.
- Frontend contact form submits to the API and shows sending/success/error states.

## Not implemented / not claimed complete
- CRM synchronization (no verified CRM API contract or credentials provided).
- Admin authentication and lead-management UI.
- Alembic migrations.
- Redis-backed rate limiting / Cloudflare Turnstile.
- Email/Telegram notifications.
- Production deployment, DNS or domain changes.

## Security note
The included in-memory throttle is a local MVP safeguard only, not suitable as the only production control in a multi-worker deployment.
