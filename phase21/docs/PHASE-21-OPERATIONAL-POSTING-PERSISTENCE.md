# Phase 21 — Operational Posting Persistence & Idempotency

## Delivered
- Added `operational_postings` persistence model with a unique idempotency key and SHA-256 payload fingerprint.
- Added Alembic migration `0011_operational_posting_idempotency` after revision `0010_receivables_payables`.
- Added a transaction-aware service that creates the journal entry, journal lines, and registry record in one SQLAlchemy session transaction.
- Identical retries return the original registry record; changed payload reuse is rejected.

## Important integration boundary
This phase supplies a persistence service, model, migration and tests. It does not yet expose a public/admin HTTP endpoint or wire every supplier/customer operational event to the service. The caller must commit or roll back the session transaction. Concurrent database behavior must be validated against the production PostgreSQL version; SQLite tests do not prove all concurrency guarantees.

## Validation
Run from `backend/`: `PYTHONPATH=. pytest -q` and `python -m compileall -q app tests`.
Do not run the migration against production without a separately approved deployment plan and backup.
