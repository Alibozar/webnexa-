# Phase 13 — Accounting, Tax & Payroll

## Delivered
- Authenticated cash-flow summary based on recorded payments and expenses, grouped by currency.
- Configurable tax parameter registry (`code`, label, rate in basis points, effective dates, active flag).
- Payroll register for active staff accounts, restricted by RBAC.
- Payroll draft calculation: base salary + bonus = gross; employee income-tax withholding and other deductions produce net pay; employer contribution produces total employer cost.
- Payroll lifecycle: draft → approved → paid. Status transitions are audited.
- Duplicate guard for employee + payroll month.
- Audit events for tax-rule creation and payroll creation/status changes.
- Migration `0006_accounting_tax_payroll`.
- Admin UI at `/admin/accounting`.

## Permissions
- `super_admin`: finance and payroll read/manage.
- `manager`: finance read/manage and payroll read.
- `editor`: finance read only.
- `sales`: no accounting/payroll access.
- Payroll employee listing returns only active staff ID, display name and role; no email or personal payroll details.

## Calculation and compliance caveats
- Rates are configurable in basis points (100 bps = 1%). No Uzbekistan statutory tax or payroll rates are hardcoded.
- All payroll amounts are stored as whole UZS units. This implementation is an internal estimate/register, not statutory payroll filing.
- No automatic tax filing, bank transfer, payslip delivery, pension/social reporting or government integration is implemented.
- Marking a payroll record as `paid` is a manual status assertion; the application does not transfer money or verify bank settlement.
- Confirm applicable rates, exemptions, employee classifications, reporting and deductions with a qualified Uzbekistan accountant before using payroll figures for actual payments or filings.
- Cash flow is based on existing recorded payment and expense rows, not a full double-entry general ledger. No accounting journal, trial balance, VAT return, invoice tax breakdown, FX revaluation or statutory financial statements are included.

## Validation
- Backend tests: run `pytest -q` from `backend/`.
- Migration chain: `alembic upgrade head` tested on a disposable SQLite database.
- Python compile check: `python -m compileall -q app tests`.
- No production database, server, domain, payment gateway, bank account or tax authority system was changed.
- Frontend production build/browser validation is not claimed unless separately run with installed Node dependencies.
