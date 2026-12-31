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
No dependencies were installed and no tests, migration, database connection or API runtime checks were executed in this phase.
