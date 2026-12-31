# WEBNEXA — Phase 29: Outbox Lease Migration & Repository

## Purpose
Align the Phase 27 SQLAlchemy outbox repository with the Phase 28 worker protocol. Adds processing leases, expiry recovery, and a durable `dead_letter` state.

## Files
- `backend/app/customer_ledger_outbox_model.py` — updated SQLAlchemy model contract.
- `backend/app/sqlalchemy_outbox_repository.py` — async PostgreSQL repository implementing `claim_pending(limit, lease_until)`, delivery/failure transitions, and expired-lease recovery.
- `backend/migrations/versions/0013_customer_outbox_leases.py` — additive Alembic migration after `0012_customer_ledger_outbox`.
- `tests/test_phase29_contract.py` — static contract tests.

## Transaction requirements
The application must commit the claim transaction before making the HTTP posting call. Delivery/failure updates must be committed separately. The repository intentionally does not commit internally so transaction ownership remains with the caller/session scope.

## Important limitations
This phase is not production deployment. Tests are static contract tests only; they do not exercise PostgreSQL row locks, transaction isolation, worker crashes, or the actual posting API. The host application must wire a session-per-operation repository factory and worker scheduler. Validate the Alembic chain against the real project before applying the migration. Do not run this migration against production without backup and an approved maintenance plan.
