# Phase 49 — Notification project-event dispatcher

Date: 2026-12-31
Branch: `fix/audit-remediation-2026-12`

## Implemented
- Added `backend/app/services/project_event_dispatcher.py`.
- Dispatcher claims pending/retry outbox rows using PostgreSQL `FOR UPDATE SKIP LOCKED` and a 120-second claim lease.
- Validates versioned event envelopes and maps the four supported project/task event types to Uzbek in-app notification content.
- Enqueues one in-app notification per deduplicated recipient using deterministic `outbox:<event-id>:<recipient-id>` idempotency keys.
- Completes events with a claim-token guard.
- Applies exponential retry delays and moves events to `dead_letter` after five failed attempts.
- Integrated project event processing into the existing notification worker loop.
- Added tests for event-to-notification mapping, unsupported events, and invalid batch size.

## Delivery semantics and known limitations
- Notification rows are committed before the outbox event is marked published. If the worker crashes between those commits, a retry is safe because the deterministic unique event key prevents duplicate notification rows.
- This provides idempotent database enqueueing, not exactly-once delivery to an external provider.
- Dispatcher currently creates in-app notifications only. It does not send email or Telegram.
- No PostgreSQL concurrency/lease integration test has been run in this phase.
- No production environment flag was enabled. The producer feature flag remains default-off until the dispatcher is verified in the target environment.

## Not completed / not claimed
- The six independent deployable services and separate databases are not yet extracted.
- No broker (Kafka/RabbitMQ) is introduced; the PostgreSQL outbox is the current event transport.
- No production migration, deployment, DNS change, or PR merge.

## Verification
- CI runs are initiated by the latest commits. Check both repository workflows before marking this phase passed.
