# WEBNEXA Phase 18 — Receivables & Payables API Integration

Phase 18 local deliverable archive: WEBNEXA-Phase18-Receivables-Payables-API.zip.

This repository folder contains the phase-specific validation helper, focused tests,
and implementation notes. The integrated FastAPI route implementations and schema
changes are present in the local phase archive, but are not mirrored as complete
application source files in this folder.

## API routes in local phase archive
- GET /api/v1/admin/receivables/aging?as_of=YYYY-MM-DD
- GET /api/v1/admin/payables/bills
- POST /api/v1/admin/payables/bills
- POST /api/v1/admin/payables/bills/{bill_id}/payments

## Validation
- Positive payment amounts and overpayment rejection.
- ISO date validation.
- Supplier bill status: open, partially_paid, paid.

## Limitations
- Supplier bill payments do not automatically create double-entry journal entries.
- No supplier master registry, tax withholding, FX revaluation, bank feed, or dedicated UI.
- No production migration or deployment was run.
