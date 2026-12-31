# Phase 55 — Notification idempotency key hardening

## CI checkpoint
Phase 54's WEBNEXA CI completed successfully:
https://github.com/Alibozar/webnexa-/actions/runs/52957980741

The Application CI run for the same earlier commit was still running when checked:
https://github.com/Alibozar/webnexa-/actions/runs/52957980760

## Changes
- Extracted deterministic outbox-to-notification key generation into `_notification_event_key(event_id, recipient_id)`.
- Dispatcher now uses this single helper when enqueueing each recipient notification.
- Added tests proving the key is stable for the same event/recipient and distinct across recipients.
- Added a model-level assertion that `Notification.event_key` retains its database uniqueness constraint.

## Verification boundary
These are unit and SQLAlchemy metadata contract tests. They do not substitute for a real multi-worker PostgreSQL concurrency test or prove exactly-once external delivery. The existing database unique constraint plus PostgreSQL `ON CONFLICT DO NOTHING` remains the idempotency mechanism.

Phase 55 CI must complete before the phase is marked verified.

## No production actions
No migration, production data change, feature-flag enablement, deployment, DNS change, or PR merge was performed.
