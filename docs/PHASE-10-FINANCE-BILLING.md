# Phase 10 — Finance & Billing Foundation

## Existing finance capability audit
The repository already contains accounting control and ledger/outbox work in earlier phase folders:
- `backend/app/journal_controls.py`: idempotency-key generation, payload fingerprint checks, closed-period guard and balanced journal reversal helpers.
- Phase 23 supplier ledger payload builders.
- Phase 24 customer invoice/receipt posting payload builders.
- Phase 27–30 transactional outbox, SQLAlchemy repository, retry worker, lease recovery and runtime adapters.
These older phase artifacts were inspected and preserved. They are not yet wired into the new WEBNEXA API database or finance routes. No production posting is performed by this phase.

## Delivered
- Quote persistence with line items, quantities, unit prices, calculated subtotal and total.
- Invoice persistence linked to client and optionally project/quote.
- Recorded payment persistence with currency/method/reference/date.
- Finance dashboard totals for issued invoices, recorded payments and outstanding balance.
- Finance endpoints protected by FINANCE_READ / FINANCE_WRITE.
- Migration 0005_billing chained after 0004_project_management.
- Pydantic validation tests added.

## API
- POST /api/v1/finance/quotes
- POST /api/v1/finance/invoices
- GET /api/v1/finance/invoices
- POST /api/v1/finance/invoices/{invoice_id}/payments
- GET /api/v1/finance/dashboard

## Accounting and payment limitations
- Payment entries are manual records only; no bank, Click, Payme, Stripe or other payment-provider integration.
- Invoice/quote data is operational billing data, not a statutory accounting ledger or tax invoice.
- Customer invoice and receipt posting builders and transactional outbox components in earlier phase folders have not been integrated into this API. They require a reviewed adapter and a single transaction boundary before use.
- Quote approval workflow, invoice cancellation/credit notes, refunds, exchange rates, tax configuration, invoice PDFs, payment reconciliation, project cost capture and budget variance reporting are not yet implemented.
- Payment recording needs database row locking/transaction integration tests to prevent concurrent overpayment.
- Currency conversion is not supported; totals are only meaningful within each invoice currency.
- Finance dashboard is an initial operational summary, not a full profit-and-loss or cash-flow report.
- No database migration, tests or runtime checks were executed. Do not use with real financial/customer data until the security and accounting review is complete.

## Verification
GitHub source read-back confirms the new finance modules and migration are present. Pytest, Alembic migration execution and PostgreSQL integration tests were not run in this environment. No production services, database, payment gateway, hosting or DNS were accessed.

## Next phase
Phase 11: quote approval, invoice lifecycle hardening, payment reconciliation and integration adapter design for the existing customer ledger/outbox, with idempotency and transaction-boundary tests.
