# Phase 14 — Enterprise Double-Entry Accounting & Financial Ledger

## Scope delivered
- Chart of accounts with unique code, account type, normal balance, currency, and active state.
- Journal entries with numbered headers and multiple debit/credit lines.
- Draft journal creation and explicit posting action.
- Posting validation: at least two lines, each line has exactly one positive side, and total debits equal total credits.
- Posted journal entries are immutable through the exposed API: no update/delete endpoint is provided.
- Trial balance from posted entries, with optional as-of date.
- Account ledger detail with running balance.
- Role permissions: ledger:read and ledger:manage.
- Audit events for account creation, journal creation, and journal posting.

## API
- GET /api/v1/admin/ledger/accounts
- POST /api/v1/admin/ledger/accounts
- GET /api/v1/admin/ledger/journals?status=draft|posted
- POST /api/v1/admin/ledger/journals
- POST /api/v1/admin/ledger/journals/{id}/post
- GET /api/v1/admin/ledger/trial-balance?as_of=YYYY-MM-DD
- GET /api/v1/admin/ledger/account/{id}?from_date=YYYY-MM-DD&to_date=YYYY-MM-DD

## Limitations
- Amounts use whole currency units.
- Each journal entry uses one currency.
- Invoice, payment, expense and payroll workflows are not yet automatically integrated with the ledger.
- No bank feed, tax filing, statutory mapping, period close, reversal workflow, or multi-currency revaluation.
- Production migration and deployment have not been run.
