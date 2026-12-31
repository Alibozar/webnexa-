# WEBNEXA Phase 18 — Receivables & Payables API Integration

## Delivered in local phase archive
- Customer receivables aging endpoint based on existing invoice and payment records.
- Supplier bill listing and creation endpoints.
- Supplier bill partial/full payment endpoint with overpayment protection.
- ISO date validation, due-date ordering validation, duplicate bill number protection.
- Permission checks (finance:read, finance:manage) and audit events for write operations.
- Pure helper tests for outstanding balances, payment status, and date validation.

## API
- GET /api/v1/admin/receivables/aging?as_of=YYYY-MM-DD
- GET /api/v1/admin/payables/bills
- POST /api/v1/admin/payables/bills
- POST /api/v1/admin/payables/bills/{bill_id}/payments

## Repository completeness
This phase folder contains helper, tests, and documentation. The integrated FastAPI
route implementations and schema changes are not mirrored as full source files in
this folder; they remain in the local phase archive.

## Notes and limitations
- Supplier bill payments do not automatically create double-entry journal entries.
- No supplier master registry, tax withholding, FX revaluation, bank feed integration, or dedicated frontend screen.
- No production migration or deployment was run.
