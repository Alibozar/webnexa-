# Phase 47 — Project Event Outbox Foundation

Date: 2026-12-31
Branch: `fix/audit-remediation-2026-12`
Baseline: Phase 46 commit `371a3c15e44221a80f24cb50b0e2e143569f160f`

## Implemented

- Added SQLAlchemy `ProjectEventOutbox` model with UUID identity, versioned event type field, aggregate identity, PostgreSQL JSONB payload, pending/processing lifecycle fields, retry count, lease token/expiry, error details and timestamps.
- Added additive Alembic migration `0021_project_event_outbox`, chained to `0020_notification_leases`.
- Added dispatch and lease-expiry indexes.
- Registered the model in the model package and Alembic metadata imports.
- Added `project_event_outbox_enabled` setting, defaulting to `false`.
- Added tests for feature-flag default, model contract columns and indexes.

## Safety notes

The flag is disabled by default. Existing project workflow notifications have not been switched over. No producer or dispatcher is active in this phase; therefore the new table is not yet used by application requests. No dual-write behavior was introduced.

## Not yet implemented

- Typed event envelope/payload validation.
- Caller-transaction producer helper and route integration.
- PostgreSQL `SKIP LOCKED` dispatcher, claim/retry/dead-letter behavior.
- PostgreSQL integration tests for atomicity, concurrency and lease recovery.

## Verification

The code changes are committed to the feature branch. CI validation is required before marking this phase complete. Production migration, deployment, feature-flag activation, PR merge and server access were not performed.
