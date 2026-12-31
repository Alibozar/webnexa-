# Phase 27 — SQLAlchemy Outbox Repository & Alembic Migration

## Delivered
- SQLAlchemy 2.x ORM model using PostgreSQL JSONB.
- Async repository methods to add, fetch by idempotency key, claim rows with FOR UPDATE SKIP LOCKED, and mark delivery/failure.
- Alembic revision 0012_customer_ledger_outbox, chained after 0011_operational_posting.
- Unique idempotency constraint, status/attempt checks, and partial pending-event index.
- Repository unit tests with mocked AsyncSession.

## Transaction and worker contract
Call repository operations within explicit AsyncSession.begin() scopes. Claim rows, mark them processing, and commit promptly before network I/O. After delivery, use a new transaction to mark delivered/failed. A worker crash leaving rows in processing requires a lease/reaper policy; this phase does not add that policy.

## Validation and limitations
Tests mock SQLAlchemy sessions and validate repository behavior, not real PostgreSQL locking or migration execution. The migration assumes revision 0011_operational_posting exists in the host Alembic history; verify the exact revision ID before applying. No migration was run and no production DB/server was changed.
