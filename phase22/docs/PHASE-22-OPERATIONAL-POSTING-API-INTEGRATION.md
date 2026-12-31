# Phase 22 — Operational Posting API Integration

## Delivered
- Added POST /api/v1/admin/ledger/operational-postings behind ledger:manage permission.
- Validates ISO posting date, open accounting period, active ledger accounts, currency, one-sided debit/credit lines, and balanced totals.
- Persists journal entry, journal lines, idempotency registry, and audit event through the Phase 21 service.
- Identical retries return the original operational posting record; changed payload reuse is rejected with HTTP 409.
- Added Pydantic request schemas and integrated OperationalPosting model into application metadata.

## Request example
```json
{
  "source_type": "supplier_bill",
  "source_id": "B-100",
  "event_type": "bill_created",
  "event_version": 1,
  "entry_number": "OP-100",
  "entry_date": "2026-12-31",
  "description": "Supplier bill posting",
  "currency": "UZS",
  "lines": [
    {"account_id": 10, "description": "Expense", "debit": 100000, "credit": 0},
    {"account_id": 20, "description": "Payable", "debit": 0, "credit": 100000}
  ]
}
```

## Response
Returns id, journal_entry_id, idempotency_key, status, and replayed.

## Limitations
- The endpoint creates a draft journal entry; posting/approval remains a separate controlled action.
- PostgreSQL concurrency/race behavior still requires dedicated integration testing.
- Automatic journal-line generation from supplier bills, payments, customer invoices, and receipts is not included.
- Migration 0011 must be applied through the reviewed Alembic process before production use. No production migration or deployment was run.
