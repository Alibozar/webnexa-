# Phase 68 — Notification Delivery PostgreSQL Integration Tests

## Scope
Add PostgreSQL-backed integration tests for notification delivery worker row claiming, lease recovery and claim-token fencing.

## Changes
- Added `backend/tests/test_notification_worker_postgres.py`.
- Tests create a disposable test schema dependency for the notification recipient FK when absent, then create the notification table if needed.
- Added concurrent two-row claim test.
- Added concurrent one-row claim test proving a row is not claimed twice while its lease is active.
- Added expired-lease recovery test proving a new claim token is issued.
- Verified stale claim token cannot mark a reclaimed notification delivered, while the current token can.
- Fixture tracks and removes only rows/users created by each test.

## Verification
The tests require `TEST_DATABASE_URL`. CI workflow configures a PostgreSQL 16 service and passes this environment variable to pytest. GitHub Actions for the final commit must complete before this phase is marked verified.

## Limitations
- Tests cover database claim/completion lifecycle, not SMTP or Telegram provider behavior.
- Test creates a minimal `users(id)` table only when absent. The CI database is disposable; no production schema is changed.
- No external provider exactly-once guarantee is claimed. A process crash after provider acceptance and before database completion can still lead to duplicate delivery on retry.
- No production deployment, VPS operation, migration, secret update or PR merge was performed.

## Follow-up
1. Run and inspect CI for this phase.
2. Add process-crash and provider-acceptance failure-injection tests where deterministic.
3. Review test database isolation and worker startup/recovery behavior.
