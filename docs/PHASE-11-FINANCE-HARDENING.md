# Phase 11 — Finance Hardening & Accounting Integration Boundary

## Delivered
- Added finance-manager controlled quote status transitions: draft → sent → accepted/rejected; draft and sent may also become expired. Terminal states cannot be reopened.
- Added accepted-quote expiry validation and locked quote rows during acceptance/conversion.
- Added invoice cancellation for unpaid invoices only. Paid and partially-paid invoices cannot be cancelled.
- Added optional globally unique payment Idempotency-Key with same-payload replay and conflicting-payload rejection.
- Added invoice row locking before payment balance calculation to serialize concurrent payment attempts.
- Replaced dashboard N+1 payment queries with aggregate SQL queries.
- Registered billing models in Alembic metadata; this fixes the previous omission where migrations/env.py did not import billing models.

## API changes
- PATCH /api/v1/finance/quotes/{quote_id}/status
- PATCH /api/v1/finance/invoices/{invoice_id}/cancel
- POST /api/v1/finance/invoices/{invoice_id}/payments with optional Idempotency-Key header.

## Accounting integration boundary
The existing journal-control and customer-ledger/outbox modules were reviewed but not connected. They use a separate model/base and require a transactionally shared outbox schema, ownership rules, retry semantics, and reconciliation tests. Directly invoking the existing worker from billing routes would risk a non-atomic invoice/payment-to-ledger write. Integration is therefore explicitly deferred rather than represented as complete.

## Remaining limitations
- No provider callbacks, refunds, credit notes, exchange-rate conversion, tax configuration, invoice PDF/signature, or statutory accounting compliance.
- Invoice overdue status is not persisted or automatically derived in this phase.
- Idempotency keys are global and have no expiry; clients must generate unique keys per intended payment operation.
- PostgreSQL row locks and unique constraints are relied upon; SQLite does not provide equivalent concurrency guarantees.
- If a database connection fails after commit but before the HTTP response, clients should retry with the same idempotency key.
- No production database or payment provider was accessed.

## Verification status
Source and migration definitions were reviewed. Runtime tests, PostgreSQL concurrency tests, Alembic upgrade/downgrade, and API integration tests were not executed in this environment. Do not describe this phase as production-ready until those checks pass.
