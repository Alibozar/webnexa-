# PHASE 26 — PostgreSQL login throttling integration tests and CI

**Status:** test coverage and CI configuration committed; execution result is not yet available.

## Delivered

- Added `backend/tests/test_login_throttle_postgres.py` with PostgreSQL-backed scenarios:
  - fifth failed attempt blocks the account and the shared IP;
  - successful authentication clears the account counter but preserves the IP counter;
  - concurrent failures use atomic upserts and should not lose increments.
- Added `pytest-asyncio` to development requirements.
- Updated `.github/workflows/application-ci.yml` to provision PostgreSQL 16 as a backend test service and pass `TEST_DATABASE_URL` plus a CI-only HMAC secret.
- The integration tests create the isolated `login_attempts` table from model metadata and clear its rows after each test. They do not run the production migration chain.

## Commits

- `213caf8` — PostgreSQL integration tests added.
- `90c240e` — async fixture and query correction.
- `9c95e2c` — pytest-asyncio dependency.
- `31976be` — PostgreSQL CI service.

## Verification and limits

- GitHub Actions workflow-run and combined-status queries for commit `31976befc5d4412b62cc8fc1f6174545ec7f6b1c` returned no run/status at query time. Therefore CI is **not confirmed green**.
- Tests have not been executed locally in this environment.
- The integration tests validate PostgreSQL upsert behaviour against a test table, but do not validate Alembic migration `0016` or the full FastAPI login endpoint.
- The test suite checks concurrent increments, but does not simulate a full 15-minute wall-clock cooldown expiry; this should be covered with controllable clock injection in a follow-up.
- No production database, service, DNS, or deployment was touched.

## Next gate

Run CI and fix any failures. Then add a controllable clock abstraction and test cooldown expiry/window reset. Validate Alembic upgrade/downgrade on a disposable PostgreSQL database before marking login throttling complete.
