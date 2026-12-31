# Phase 23 — Supplier Bills & Payments Ledger Integration

## Delivered
- Added deterministic payload builders for supplier bill recognition and supplier payment recognition.
- Supplier bill mapping: debit expense/inventory account; credit accounts payable.
- Supplier payment mapping: debit accounts payable; credit cash/bank.
- Payloads carry stable source identifiers and event types for the Phase 21 idempotency service and Phase 22 operational-posting API.
- Added tests for account direction, amount, identifiers, and invalid dates/amounts.

## Scope and limitations
This phase provides validated payload preparation only. It does not yet automatically call the API from supplier CRUD/payment routes, update supplier bill balances, or atomically persist the source transaction and journal entry. Account IDs must be configured and validated by the caller. No production migration or deployment is included.
