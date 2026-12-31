# WEBNEXA — Phase 35: Notification Delivery Reliability Audit

## Scope
Review the notification worker and delivery dispatcher for concurrency, retry behavior, crash recovery, duplicate delivery, and operational visibility. This is a repository-level review; no production host, database, email account, or Telegram bot was accessed.

## Findings

### NTF-35-01 — Retry and dead-letter transitions now have regression coverage
Added tests for successful provider delivery, transient provider failure scheduling a retry, and the fifth failure moving the notification to dead-letter. These are unit tests using fake DB/provider objects; they do not replace PostgreSQL concurrency tests.

### NTF-35-02 — Delivery semantics are at-least-once, not exactly-once (Medium)
The worker holds a PostgreSQL row lock while calling the external provider and commits the delivered state afterward. If the provider accepts a message but the worker process or database connection fails before the commit, the row can be retried and the recipient may receive a duplicate. SMTP and Telegram send calls are not transactionally coupled to PostgreSQL. Do not describe this pipeline as exactly-once.

### NTF-35-03 — No durable claim lease or stale-claim recovery field (Medium)
The current worker uses a transaction-scoped `FOR UPDATE SKIP LOCKED` lock and sends within that transaction. This prevents two healthy workers from claiming the same locked row concurrently, but a long provider call holds a DB transaction and row lock. A separate durable lease (claimed_at/lease_expires_at/worker_id) is not implemented. A process crash releases the DB lock; the notification remains pending and can be retried, subject to duplicate risk if provider accepted it first.

### NTF-35-04 — Error text may retain provider response details (Low/Medium)
`last_error` stores exception text up to 1000 characters. Provider exceptions may include recipient or transport details. Operational endpoint currently returns only `error_present`, which is good, but DB access and logs still need access controls and retention policy.

### NTF-35-05 — Event-key uniqueness exists, but producer idempotency coverage is incomplete (Medium)
The model has a nullable unique `event_key`; the current notification create route does not accept or enforce a stable event key. Other producers must be reviewed to prove retries cannot create duplicate rows.

## Phase 35 changes
- Added unit tests for success, retry, and dead-letter behavior in `backend/tests/test_notification_delivery.py`.
- No production schema or deployment changes.
- No exactly-once claim is made.

## Required follow-up
1. Add stable idempotency keys to notification-producing business transactions and enforce conflict-safe inserts.
2. Decide whether a durable lease/outbox claim model is needed before scaling workers.
3. Define provider-specific duplicate mitigation where supported; SMTP cannot provide a universal idempotency guarantee.
4. Add PostgreSQL integration tests with two concurrent workers and process interruption around provider acceptance/DB commit.
5. Sanitize provider exception content and define retention/access policy for `last_error`.

## Acceptance status
PARTIAL. Unit test cases were added, but they have not yet been run in GitHub Actions in this phase. PostgreSQL concurrency and crash-window tests remain outstanding. Production remains NO-GO until the full release checklist and deployment verification are completed.
