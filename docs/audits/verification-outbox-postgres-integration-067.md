# Phase 67 — Verification Email Outbox PostgreSQL Integration

## Scope
Add PostgreSQL-backed integration coverage for the verification-email outbox claim and lease lifecycle, complementing the project-event outbox coverage.

## Changes
- Added a disposable PostgreSQL fixture using `TEST_DATABASE_URL`.
- Added a concurrent claim test proving two workers can claim distinct queued verification-email rows.
- Added an expired-lease recovery test proving a row can be reclaimed with a new claim token.
- Verified the stale token cannot finish the reclaimed row, while the current token can complete it.
- Tests clean up only rows created by each test and skip when `TEST_DATABASE_URL` is not configured.

## Important implementation detail
The verification outbox functions import `SessionLocal` from `app.db` inside the function, so the integration fixture patches the shared `app.db.SessionLocal` factory rather than a module-level name.

## Verification
GitHub Actions for the final commit must complete before this phase is marked CI-verified. PostgreSQL integration tests require the CI-provided `TEST_DATABASE_URL`.

## Limitations
- Tests use a disposable PostgreSQL database; they do not exercise production data or provider delivery.
- Lease expiry is forced by updating the test row rather than waiting 120 seconds.
- Notification delivery outbox PostgreSQL integration is still outstanding.
- External email/Telegram exactly-once delivery is not guaranteed; a crash after provider acceptance but before DB completion can still result in a duplicate on retry.
- No production deployment, VPS operation, migration, secret update or PR merge was performed.

## Follow-up
1. Add PostgreSQL integration coverage for notification delivery claim/lease state.
2. Validate notification worker recovery after expiry and stale-token fencing.
3. Run CI and inspect any failures before proceeding to provider failure-injection.
