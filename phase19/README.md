# Phase 19 — Operational Finance to Double-Entry Ledger Posting

## Delivered foundation
- Supplier bill recognition: debit expense/inventory, credit accounts payable.
- Supplier payment: debit accounts payable, credit cash/bank.
- Customer invoice: debit accounts receivable, credit revenue.
- Customer receipt: debit cash/bank, credit accounts receivable.
- Draft journal builder validates ISO date, required fields, currency, and balanced journal lines.
- Draft-only output; no automatic posting or database mutation.

## Safety controls required before persistence
The caller must verify ledger account existence, active state, currency compatibility, open accounting period, and source-document idempotency. Test account IDs are illustrative only.

## Remaining
No automatic creation from Phase 18 events, source-document links/idempotency, tax splitting, FX, inventory costing, reversal workflows, UI, production migration, or deployment.
