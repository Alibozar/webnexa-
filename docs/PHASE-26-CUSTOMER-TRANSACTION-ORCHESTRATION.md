# Phase 26 — Customer Transaction Orchestration

## Delivered
- Introduced a transactional-outbox application service for customer invoice and receipt posting events.
- Source mutation callback and outbox insertion are designed to run inside the same caller-owned database transaction.
- Stable event identity prevents duplicate outbox enqueue operations.
- Dispatcher sends pending payloads to the Phase 25 posting adapter contract using the same idempotency key.
- Delivery result validation and bounded exponential retry scheduling.
- PostgreSQL outbox DDL helper with unique idempotency key and pending-event index.

## Required host integration
1. Open a database transaction.
2. Persist/update the invoice or receipt source record.
3. Call `enqueue_customer_posting` with `save_source` wired to the source persistence callback (or a no-op if already saved inside the transaction).
4. Commit both changes together; roll back both on failure.
5. Run a worker using `dispatch_pending_customer_events`; its repository must atomically claim rows (e.g. `FOR UPDATE SKIP LOCKED`) and persist attempts/status.
6. Adapt the `post(payload, key)` callback to the authenticated Phase 25 adapter and the server's agreed idempotency header.

## Safety and limitations
The outbox makes the local source update and event enqueue atomic when the host calls it inside one DB transaction. Delivery to the remote posting API is at-least-once; exactly-once effects depend on the receiving API's idempotency enforcement. A timeout can leave an ambiguous remote outcome, so retries MUST reuse the same key. This phase supplies a repository protocol and DDL helper, not a concrete SQLAlchemy repository, migration, worker scheduler, or live route wiring. No production database changes or deployment were performed.