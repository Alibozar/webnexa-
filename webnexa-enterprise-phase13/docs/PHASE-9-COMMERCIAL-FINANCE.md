# Phase 9 — Commercial & Financial Management

## Delivered
- Service price catalogue with active/inactive flag, unit, currency and price.
- Commercial quote registry with unique quote number, client, amount, status and validity date.
- Contract registry with client/project reference, contract number, amount, status, signed date and file reference metadata.
- Invoice registry with issue/due dates and statuses.
- Payment recording with invoice/currency validation and overpayment prevention; invoice status moves to `partially_paid` or `paid`.
- Expense register with optional project association.
- Finance summary grouped by currency: invoiced, received, expenses and outstanding balance.
- Finance API protected by existing CRM read/manage RBAC permissions and audit logging for create operations.
- Admin UI at `/admin/finance` and dashboard navigation.
- Alembic migration `0004_commercial_finance` creates six new tables if missing.

## Important accounting boundaries
- Currency totals are intentionally kept separate. No FX conversion is performed.
- No tax/VAT calculation, accounting ledger, bank reconciliation, payroll, or statutory reporting is implemented.
- Quotes and contracts are registry records only; PDF generation, e-signature, legal template validation and document storage are not implemented.
- Service prices are not yet connected to quote line items; quotes currently store a manually entered total.
- Project profitability by project is not yet calculated in the UI. Expenses and invoices carry optional project IDs for a later profitability report.
- API supports creating records and reading them. Update/void/delete workflows and approval controls remain future work.

## Validation
See `PHASE-9-VALIDATION.md`. Migration is prepared but not executed against any database. No server deployment or live data changes were made.
