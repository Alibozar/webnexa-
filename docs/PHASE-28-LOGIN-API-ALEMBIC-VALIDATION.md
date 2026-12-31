# PHASE 28 — Login API and Alembic migration validation

**Status:** endpoint tests and CI migration checks committed; execution not yet confirmed.

## Delivered

### Login endpoint tests

Added `backend/tests/test_auth_login.py` with isolated FastAPI dependency overrides and scenarios for:
- blocked login request;
- unknown username;
- incorrect password;
- inactive user;
- successful login response and expiry metadata.

These tests stub database/throttle functions and verify endpoint response behaviour. They do not replace the PostgreSQL throttle integration tests.

### Alembic migration checks in CI

Updated `.github/workflows/application-ci.yml` so the backend job uses its disposable PostgreSQL service to run:

```bash
alembic upgrade head
alembic downgrade base
alembic upgrade head
```

This exercises the full migration chain, including revision `0016_login_attempt_throttling`, in CI before running pytest.

## Commits

- `996cac0` — login API tests.
- `bfa1eb3` — Alembic upgrade/downgrade validation in CI.

## Verification status

The GitHub Actions workflow-run and combined-status queries for `bfa1eb38efd216a0b577eccd94a53403323d69b3` returned no run/status at query time. No test or migration execution is therefore claimed as successful.

The API tests are written but have not been executed in this environment. The migration chain has not been run against a local or production database during this session.

## Follow-up

1. Obtain the CI run and inspect backend/frontend job logs.
2. Fix any import, fixture, migration or assertion failures.
3. Confirm migration `0016` creates and removes its table cleanly in the disposable database.
4. Review the complete login test suite for test isolation and shared app dependency overrides.

No production DB, server, DNS, or deployment was changed.
