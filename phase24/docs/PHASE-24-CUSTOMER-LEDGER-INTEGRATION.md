# Phase 24 — Customer Invoices & Receipts Ledger Integration

## Delivered
- Deterministic posting payload builder for customer invoice recognition.
- Deterministic posting payload builder for customer receipts.
- Invoice mapping: debit accounts receivable; credit revenue.
- Receipt mapping: debit cash/bank; credit accounts receivable.
- Stable source identifiers and event names are included for downstream idempotency.
- Tests cover account direction, values, identifiers, invalid amounts, invalid dates and missing references.

## Limitations
This phase prepares payloads only. It does not yet invoke the operational-posting API from customer invoice or receipt routes, update customer balances, allocate partial receipts across invoices, calculate VAT/withholding, or atomically commit source and journal records. Account IDs and tax treatment must be configured and validated by the caller. No production migration or deployment was performed.
