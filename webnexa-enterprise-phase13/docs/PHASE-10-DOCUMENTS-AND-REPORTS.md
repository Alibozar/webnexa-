# WEBNEXA — Phase 10: Documents and Financial Exports

## Delivered
- PDF generation for a saved commercial quote.
- PDF contract information sheet for a saved contract record.
- UTF-8 CSV export for invoices, payments and expenses.
- Authenticated API routes protected by the `crm:read` permission.
- Finance dashboard download actions for quote PDFs, contract PDFs and the CSV report.
- Unicode-capable DejaVu font registration for Uzbek Latin characters when the server font is available.
- Export endpoints do not change financial records or perform external transactions.

## API routes
- `GET /api/v1/admin/finance/quotes/{quote_id}/pdf`
- `GET /api/v1/admin/finance/contracts/{contract_id}/pdf`
- `GET /api/v1/admin/finance/reports/export.csv`

All routes require a valid administrator bearer token with `crm:read`.

## Important legal and accounting limits
- The contract PDF is a draft information sheet, not a complete legally reviewed contract or electronic signature.
- Before signing, add the parties' full legal details, scope, acceptance procedure, payment schedule, liability, confidentiality, personal-data terms and dispute resolution clauses; obtain qualified legal review.
- The CSV is an operational export, not a statutory tax, accounting or VAT report.
- No bank, payment provider, tax authority or e-invoice service is connected.
- Currency totals remain separate; there is no FX conversion.
- No automatic tax, VAT or withholding calculation is performed.

## Validation
- Backend tests: 12 passed.
- Python compileall: passed.
- FastAPI reports two deprecation warnings for the existing `@app.on_event('startup')` handler.
- Frontend production build was not run because `node_modules` is not present in this environment.
- No production database migration, deployment, domain purchase or live financial operation was performed.
