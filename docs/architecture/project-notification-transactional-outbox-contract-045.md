# WEBNEXA — Project → Notification Transactional Outbox Contract (Phase 45)

**Repository:** `Alibozar/webnexa-`  
**Baseline ref:** `61acaf71e69abf02b1a26274166ff79cfabaef2e`  
**Branch:** `fix/audit-remediation-2026-12`  
**Scope:** design contract, acceptance tests and rollback plan. No runtime code or database changes in this phase.

## 1. Current-state findings

Inspected implementation:
- `backend/app/api/routes/projects.py` calls `project_recipient_ids()` and `emit_workflow_notification()` when project status/owner changes and when tasks are created/reassigned.
- `backend/app/services/workflow_events.py` queries active client-linked User rows and adds Notification rows directly to the caller's AsyncSession; it flushes but does not commit.
- The caller commits the Project/ProjectTask mutation and Notification rows together. This currently gives one-transaction atomicity.
- `backend/app/services/notifications.py` supports a PostgreSQL unique `event_key` insert with conflict handling.
- `backend/app/models/notifications.py` has a unique nullable event_key plus delivery status, retry and claim lease fields.
- Existing tests cover provider delivery success/failure/dead-letter, notification schema event_key validation and a minimal callable assertion for workflow event emission.
- No dedicated integration test was found for atomic Project + outbox persistence, rollback, duplicate consumer delivery or outbox lease recovery.

## 2. Target behavior

The Project domain must persist its business mutation and a durable event record in the **same database transaction**. A separate dispatcher/consumer later turns committed outbox events into Notification records.

Required invariant:

> If the Project transaction commits, its corresponding outbox event is committed too. If the Project transaction rolls back, neither the Project mutation nor its outbox event exists.

The dispatcher must not call SMTP or Telegram. Its responsibility is only to transfer a committed domain event into the Notification domain's durable queue. Existing notification delivery workers remain responsible for external provider delivery.

## 3. Proposed event contract

Event types:
- `project.status_changed.v1`
- `project.assigned.v1`
- `task.created_assigned.v1`
- `task.assigned.v1`

Required envelope:
- `event_id`: UUID, globally unique and immutable.
- `event_type`: versioned event name.
- `occurred_at`: UTC ISO-8601 timestamp.
- `aggregate_type`: `project` or `project_task`.
- `aggregate_id`: UUID string.
- `aggregate_version`: optional monotonic version if the aggregate gains a version field; do not invent one from timestamps.
- `producer`: `project-service` (logical name even while monolith-hosted).
- `correlation_id`: request/trace correlation ID when available; nullable until middleware supplies one.
- `payload`: immutable JSON snapshot containing only the fields required to render and route the notification.

Suggested payload for project status:
```json
{
  "project_id": "uuid",
  "project_name": "Website redesign",
  "new_status": "in_progress",
  "recipient_ids": ["uuid"]
}
```

Suggested payload for assignment:
```json
{
  "project_id": "uuid",
  "project_name": "Website redesign",
  "new_owner_id": "uuid",
  "recipient_ids": ["uuid"]
}
```

Task events should include task_id, task_title, project_id and recipient_ids. Recipient IDs are a point-in-time snapshot determined in the Project transaction; consumer must not silently recompute recipients later because membership may change between event creation and delivery.

Do not include credentials, password hashes, access tokens, provider secrets or unnecessary personal data.

## 4. Proposed outbox persistence

Proposed table: `project_event_outbox`.

| Field | Proposed type/constraint | Purpose |
|---|---|---|
| id | UUID PK | Stable event ID |
| event_type | VARCHAR(100), not null | Versioned event name |
| aggregate_type | VARCHAR(40), not null | Project/task |
| aggregate_id | UUID, not null, indexed | Aggregate reference |
| payload | JSONB, not null | Immutable event snapshot |
| status | VARCHAR(20), not null, default pending | pending / processing / published / dead_letter |
| attempts | INTEGER, not null, default 0 | Dispatch attempt count |
| next_attempt_at | timestamptz, nullable, indexed | Retry scheduling |
| claim_token | UUID, nullable, indexed | Lease ownership |
| claimed_until | timestamptz, nullable, indexed | Lease expiry |
| last_error | VARCHAR(500), nullable | Sanitized failure type |
| created_at | timestamptz, not null | Event creation time |
| published_at | timestamptz, nullable | Successful enqueue time |

No FK to Notification or User should be introduced for the eventual service boundary. The payload holds opaque recipient IDs. During the initial monolith phase, PostgreSQL JSONB is acceptable; validate the payload with a versioned schema at the application boundary.

Suggested indexes:
- partial/compound index for due pending/retry events ordered by created_at;
- index on aggregate_type + aggregate_id for support/audit queries;
- unique event id (primary key).

Do not create this table until migration review confirms the repository's current Alembic head and downgrade conventions.

## 5. Producer transaction contract

For each Project/Task command:
1. Load and authorize the aggregate.
2. Validate the requested transition/assignee.
3. Apply the business state change.
4. Build an immutable event payload and recipient snapshot.
5. Insert one outbox row in the same AsyncSession.
6. Commit once.

Do not commit the outbox independently. Do not make network calls in the producer transaction. If outbox insertion fails, the business mutation must roll back.

Event identity/idempotency:
- Generate one event UUID per accepted business transition.
- Repeated HTTP request idempotency is a separate concern; the current API does not expose a project command idempotency key. Do not claim request-level deduplication until one is implemented.
- Consumer idempotency uses the stable event_id mapped to a deterministic Notification event key, for example `outbox:<event_id>:<recipient_id>`.
- A duplicate consumer delivery must resolve to the existing Notification, not create a second notification.

## 6. Dispatcher/consumer contract

Initial monolith implementation:
1. Claim one due outbox row with `FOR UPDATE SKIP LOCKED`.
2. Set claim_token and claimed_until, commit claim.
3. Validate the event type and payload schema.
4. For each unique recipient, call the existing idempotent notification enqueue service using the deterministic event key.
5. Mark the outbox row published only after all recipient notification rows have been persisted.
6. Make Notification inserts and outbox published status one DB transaction in this initial shared-database phase.
7. On transient failure, clear lease and schedule bounded exponential retry; after a documented maximum, dead-letter and alert.
8. A stale worker may only complete a row when its claim_token still matches.

Important: the current Notification unique key is globally unique, and existing workflow keys append recipient ID. Preserve this uniqueness and validate event-key length. Define how a partially processed multi-recipient event resumes; deterministic per-recipient event keys make replay safe.

When Notification becomes a separate service/database, replace direct Notification inserts with a broker/API contract and use broker publisher confirms plus an outbox relay. Do not carry the shared-DB transaction assumption into the split architecture.

## 7. Acceptance test matrix

These tests are required before the implementation is considered complete.

| ID | Scenario | Expected result |
|---|---|---|
| OUT-01 | Project status update succeeds | Project status and exactly one matching outbox event commit |
| OUT-02 | Outbox insert raises during project update | Entire Project transaction rolls back |
| OUT-03 | Project update validation fails | No outbox event is created |
| OUT-04 | Task assignment succeeds | Task update and assignment event commit atomically |
| OUT-05 | Same outbox event is delivered twice | One Notification per recipient; second pass is a no-op |
| OUT-06 | Two dispatchers claim concurrently | One active lease owner per row; no double claim |
| OUT-07 | Dispatcher crashes after claim | Expired lease permits later reclaim |
| OUT-08 | Consumer fails before commit | Notification rows and published status both roll back |
| OUT-09 | Consumer succeeds | Notifications and published status commit together |
| OUT-10 | One recipient appears twice in payload | Recipient is deduplicated; one notification created |
| OUT-11 | Unknown event type or invalid payload | No Notification created; event goes to controlled dead-letter path |
| OUT-12 | Failure retry limit reached | Event becomes dead_letter; no infinite hot loop |
| OUT-13 | Worker loses lease before completion | Stale claim cannot mark event published |
| OUT-14 | Existing project/task API response | Response schema/status remains unchanged |
| OUT-15 | Existing notification delivery tests | Existing delivered/retry/dead-letter behavior remains unchanged |

Tests must use PostgreSQL for `SKIP LOCKED`, unique constraints and transactional rollback behavior. SQLite-only tests are insufficient evidence for concurrency semantics.

## 8. Operational and security requirements

- Metrics: pending count, oldest pending age, processing count, retry count, dead-letter count, dispatch latency and lease reclaim count.
- Logs: event_id, event_type, aggregate_id, attempt and correlation_id; never log secrets or full sensitive payloads.
- Worker has least-privilege DB access; after service separation, Project must not have Notification DB credentials.
- Bound batch size, provider-independent dispatch timeout, retry backoff and dead-letter retention.
- Alert when oldest pending age exceeds the agreed service objective or dead-letter count increases.
- Document manual replay procedure and ensure replay remains idempotent.
- Retention/deletion policy must preserve required audit evidence and comply with applicable privacy obligations.

## 9. Rollback plan

Before enabling dispatcher:
1. Keep existing `emit_workflow_notification()` path operational behind a feature flag or deployable code switch.
2. Deploy schema additively; do not drop existing Notification columns/tables.
3. Run migration upgrade and downgrade in a disposable PostgreSQL test database.
4. Deploy producer/consumer disabled; verify no event processing.
5. Enable outbox producer and consumer in a controlled environment; compare expected event and notification counts.
6. If failures occur, disable the consumer first. Keep outbox rows for diagnosis/replay.
7. Revert producer to the legacy same-transaction emitter only after ensuring no committed outbox event is silently abandoned; drain or safely replay pending events.
8. Do not delete outbox data or reverse production migration without explicit approval and a reviewed recovery plan.

The rollback must avoid dual-writing both legacy notifications and outbox notifications for the same event, which would create duplicates.

## 10. Implementation sequence for next phase

1. Inspect Alembic current head and existing migration naming/constraints.
2. Add outbox model and additive migration.
3. Add versioned event schemas and a producer helper that accepts the caller's AsyncSession.
4. Replace Project/Task direct Notification inserts with outbox writes, preserving one commit.
5. Add a lease-based dispatcher that enqueues via the existing idempotent notification service.
6. Add PostgreSQL integration tests for atomicity, replay, concurrency, lease recovery and failure rollback.
7. Run backend unit/integration suite and frontend CI; record skipped tests explicitly.
8. Verify migration upgrade/downgrade on disposable PostgreSQL.
9. Only after evidence, propose controlled staging enablement. Production migration/deployment requires separate explicit approval.

## 11. Phase 45 outcome

**Completed:** source inspection, current-state gap analysis, event envelope, outbox table contract, producer/consumer semantics, acceptance matrix and rollback plan.

**Not performed:** code changes, migration creation/execution, worker changes, runtime tests, production DB access, deployment or PR merge.

**Next:** Phase 46 — implement the additive outbox schema and producer/consumer path behind a safe feature switch, then add PostgreSQL integration tests.
