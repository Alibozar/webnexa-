# Phase 71 — Durable Notification Delivery Attempt Schema

## Scope
Introduce a durable database record for each external notification delivery attempt. This phase adds the persistence model, additive Alembic migration, metadata registration, and PostgreSQL constraint tests. It does not change provider dispatch behavior.

## Changes
- Added `NotificationDeliveryAttempt` mapped to `notification_delivery_attempts`.
- Added UUID primary key and foreign key to `notifications.id` with `ON DELETE CASCADE`.
- Added attempt number, channel, provider, status, correlation ID, provider message ID, sanitized error code, start/acceptance/completion timestamps.
- Added unique constraint on `(notification_id, attempt_number)`.
- Added indexes for notification ID, status, and correlation ID.
- Added Alembic revision `0022_delivery_attempts`, descending from `0021_project_event_outbox`. Downgrade removes only the new indexes and table.
- Registered the model in application metadata and Alembic environment.
- Added PostgreSQL integration tests for persistence, duplicate attempt-number rejection, and invalid notification foreign-key rejection.

## Important boundaries
- Provider send paths are not yet writing attempt rows. This is intentionally deferred to Phase 72 so transaction boundaries and ambiguous provider outcomes can be handled explicitly.
- No provider idempotency guarantee is introduced. SMTP and Telegram acceptance can still be ambiguous after a process/database failure.
- Status is stored as a bounded string; application-level transition rules and database CHECK constraints are not part of this phase.
- Migration is committed as code only. It has not been run against production or any live server.
- Tests require `TEST_DATABASE_URL` and use a disposable PostgreSQL database. A skipped integration test is not a pass.

## Verification
GitHub Actions results must be checked against the final phase commit before declaring CI successful. No production migration, deployment, PR merge, or live provider operation was performed.

## Next
Phase 72 should add attempt lifecycle writes around provider I/O, including durable pre-send creation, provider acceptance recording, completion, and an explicit ambiguous-outcome state. Tests should inject crashes/failures between each persistence boundary.
