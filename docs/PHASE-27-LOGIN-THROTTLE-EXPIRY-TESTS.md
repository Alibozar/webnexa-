# PHASE 27 — Deterministic login-throttle expiry tests

**Status:** clock seam and expiry integration test committed; CI execution remains unconfirmed.

## Changes

- Added a private UTC clock function (`_utcnow`) to the login-throttle service. Production behaviour still uses UTC wall time; tests can replace the clock deterministically.
- Added a PostgreSQL integration test that:
  1. records five failed attempts;
  2. confirms the account is blocked;
  3. advances the test clock by 16 minutes;
  4. confirms the cooldown has expired;
  5. records a new failure and confirms the failure window resets to one attempt with no active block.
- Existing integration coverage remains for the fifth-failure threshold, account/IP counters, and concurrent upserts.

## Commits

- `1830737` — injectable UTC clock seam.
- `c2ab6e3` — cooldown expiry and window-reset test.

## Verification

- GitHub Actions workflow-run and combined-status queries for `c2ab6e36e80f5019e5f4b8c0d16e601b5092ad88` returned no run/status at query time.
- No local test execution was available in this work session.
- The test uses a PostgreSQL table created from SQLAlchemy model metadata. It does not validate Alembic revision `0016` or the full authentication endpoint.
- Therefore the implementation is not yet marked verified or production-ready.

## Remaining release gates

1. Obtain a successful GitHub Actions run and resolve any test failures.
2. Run Alembic upgrade and downgrade against a disposable PostgreSQL database.
3. Add full endpoint tests for unknown username, incorrect password, inactive user, correct password, and blocked requests.
4. Review cleanup/retention for old `login_attempts` rows and proxy IP configuration before production deployment.

No production database, live service, DNS, or deployment was changed.
