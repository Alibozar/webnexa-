# WEBNEXA API foundation

FastAPI backend scaffold for the WEBNEXA public site and CRM foundation.

## Local setup
1. Use Python 3.11+.
2. Create a virtual environment and install `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set a local PostgreSQL database URL.
4. Apply migrations: `alembic upgrade head` from the `backend` directory.
5. Start: `uvicorn app.main:app --reload` from the `backend` directory.

## Initial endpoints
- `GET /api/v1/health` — liveness only; does not prove database readiness.
- `POST /api/v1/leads` — accepts a consented public enquiry and persists it in PostgreSQL.

## Security and limitations
- Public lead intake is unauthenticated by design; add edge/API rate limiting, bot protection, request-size limits and abuse monitoring before public exposure.
- No admin authentication, RBAC, CRM endpoints, email, Telegram or payment integrations exist yet.
- CORS origins must be set explicitly for the intended environment.
- Never commit a real `.env`, credentials or production data.
- No production database has been created or migrated.
- Migrations must be reviewed and applied only to a local/test database at this stage.

## Verification
No dependencies were installed and no tests, migration, database connection or API runtime checks were executed as part of this commit.
