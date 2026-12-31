# Phase 48 — Project transactional outbox producer and route integration

Date: 2026-12-31
Branch: `fix/audit-remediation-2026-12`

## Objective
Connect project/task write paths to the Phase 47 outbox foundation while preserving the existing notification path as the default.

## Implemented
- Added `backend/app/services/project_event_producer.py`.
- Producer accepts the caller's `AsyncSession`, validates an explicit event allowlist, snapshots and deduplicates recipient UUIDs, stores a versioned payload, flushes in the caller's transaction, and never commits.
- Integrated four versioned event types:
  - `project.status_changed.v1`
  - `project.assigned.v1`
  - `task.created_assigned.v1`
  - `task.assigned.v1`
- Project and task update routes now branch on `PROJECT_EVENT_OUTBOX_ENABLED`:
  - disabled (default): existing `emit_workflow_notification()` behavior remains unchanged;
  - enabled: writes the outbox event instead of dual-writing legacy notifications.
- Added producer tests for transaction ownership, recipient deduplication, unsupported event rejection, and empty-recipient rejection.

## Transaction and compatibility properties
- The outbox insert uses the same request session as the project/task mutation. The route's existing commit therefore commits both together; a rollback should roll back both.
- Producer does not commit independently.
- Feature flag remains default-off. No production environment variable was changed.
- No dispatcher or notification consumer was added in this phase. With the flag enabled, events will remain pending until a separately implemented and verified dispatcher is deployed. Therefore do not enable the flag in production yet.

## Not completed / not claimed
- No PostgreSQL integration or rollback test executed in this phase.
- No event dispatcher, retry/dead-letter runtime, or consumer idempotency implementation.
- No independent service process/database extraction yet.
- No production migration, deployment, DNS change, or PR merge.

## Verification
- GitHub Actions result for this commit is pending at report creation; check the workflow before treating this phase as passed.
- Static code review only; CI must execute the automated tests.
