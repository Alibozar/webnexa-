# Phase 46 — Project Notification Outbox Implementation Readiness Audit

Date: 2026-12-31
Repository: Alibozar/webnexa-
Branch: fix/audit-remediation-2026-12
Baseline commit: 693a56858a74e543aa677917e7931f7c12aee08f

## Status

This phase is a source-backed implementation-readiness audit. It does not add a database table, migration, model, producer, dispatcher, or runtime switch. No production database or deployment was accessed.

Phase 45 CI run 52954119202 completed successfully with conclusion `success`.

## Verified current behavior

1. `backend/app/api/routes/projects.py` calls `project_recipient_ids()` and `emit_workflow_notification()` directly in project status/owner changes, task creation, and task reassignment.
2. `backend/app/services/workflow_events.py` adds `Notification` rows to the caller's `AsyncSession` and flushes; it does not commit. Thus the current business mutation and in-app notification are committed in the same transaction.
3. `backend/app/services/notifications.py` provides `enqueue_in_app_notification()` with PostgreSQL unique-event-key conflict handling and recipient ownership validation.
4. `Notification.event_key` is `String(180)`, nullable and unique. The proposed deterministic key `outbox:<event_uuid>:<recipient_uuid>` fits this limit.
5. The model registry and Alembic `env.py` explicitly import registered models. A new model must be added to both.
6. The actual migration files currently present are:
   - `0018_verification_email_outbox.py`
   - `0019_verification_email_outbox_leases.py`
   - `0020_notification_worker_leases.py`
   New revision identifiers must remain at most 32 characters. The prior CI failure from a longer revision identifier is documented in Phase 42.

## Critical implementation constraints

### Feature-switch behavior
A disabled outbox producer must continue using the existing notification path. It must not silently stop notifications. When enabled, a request must use the outbox path only; do not dual-write both legacy Notification rows and outbox rows.

### Transaction boundary
The project/task mutation and outbox insert must use the same caller-owned AsyncSession and transaction. The producer must flush if needed but must never commit.

### Dispatcher boundary
The dispatcher must enqueue in-app Notification rows only. It must not send SMTP or Telegram messages; the existing notification delivery worker remains responsible for external channels.

### Idempotency and recipient integrity
Use `outbox:<event_id>:<recipient_id>` as the deterministic notification event key. Deduplicate recipient snapshots before insertion. The unique notification key and recipient ownership check must remain authoritative.

### Lease and failure handling
Claims must use PostgreSQL `FOR UPDATE SKIP LOCKED`, a unique claim token, and an expiry. Completion must be token-guarded. Retry exhaustion must move the event to dead-letter. A stale worker must not overwrite a newer claim.

## Required next implementation sequence

1. Add a `ProjectEventOutbox` SQLAlchemy model with validated event types, JSONB payload, status, attempts, next-attempt time, claim token/expiry, last error, created/published timestamps, and indexes supporting pending-event claims.
2. Register the model in `backend/app/models/__init__.py` and `backend/migrations/env.py`.
3. Add an additive Alembic migration chained to the verified current head. Use a revision ID no longer than 32 characters.
4. Add a typed producer helper that accepts the caller's `AsyncSession`, snapshots/deduplicates recipients, and never commits.
5. Add a feature switch defaulting off. Off means legacy notification behavior; on means outbox-only producer behavior.
6. Add a dispatcher that claims, validates, idempotently enqueues notifications, and marks events published in a single database transaction. Keep provider I/O out of this dispatcher.
7. Add unit tests and PostgreSQL integration tests for atomic commit/rollback, duplicate event handling, concurrent claims, expired lease recovery, stale-token protection, retry/dead-letter, recipient deduplication, and unchanged API responses.
8. Run migration upgrade/downgrade and full CI. PostgreSQL integration results must be reported as skipped if the CI environment does not supply a real PostgreSQL test URL.

## Acceptance and safety gate

Do not enable the feature switch in production until:
- migration upgrade and downgrade pass against a disposable PostgreSQL database;
- integration tests prove mutation/outbox atomicity and concurrent claim safety;
- the dispatcher is deployed and observable before producer cutover;
- legacy producer fallback has been verified;
- rollback disables the dispatcher/producer path without deleting pending outbox records.

## Out of scope

No production migration, deployment, DNS/domain change, secrets generation, external provider call, PR merge, or server access was performed.
