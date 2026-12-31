# Phase 17 — Accounts Receivable & Accounts Payable

## Delivered
- Receivables/payables aging calculation helper.
- Outstanding balance and partial-payment validation.
- Aging buckets: current, 1–30, 31–60, 61–90, and over 90 days.
- Supplier bill and payment schema definitions are maintained in the local Phase 17 package.

## Integration status
The calculation module and tests are included here. The local project also contains SQLAlchemy models and migration 0010. The full integrated API/UI workflow has not yet been committed to this repository.

## Limitations
No customer collection endpoints, supplier payment API/UI, automatic journal posting, bank integration, tax withholding, or FX revaluation.
