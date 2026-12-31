# Phase 12 — Enterprise Analytics, KPI & Business Intelligence

## Delivered
- Authenticated endpoint: `GET /api/v1/admin/analytics/overview`.
- Optional inclusive `from_date` and `to_date` filters in ISO `YYYY-MM-DD` format; invalid ranges are rejected.
- Lead funnel counts and conversion rate.
- Deal counts, win rate, stage/currency pipeline totals and probability-weighted values.
- Payments, expenses, issued invoices and outstanding invoice balances grouped by currency.
- Project-level attributed payments and expenses, budget and cash margin.
- Active-project and overdue-project counts.
- Staff task workload counts: assigned, completed and currently overdue.
- Admin UI at `/admin/analytics`, linked from the admin dashboard.
- Tests for date filtering, currency separation, weighted pipeline calculations, staff task counts and endpoint authentication.

## KPI definitions and caveats
- Lead conversion rate = leads with a CRM client link or `won` status / all leads in the selected lead-created period.
- Deal win rate = won deals / (won + lost deals) in the selected deal-created period.
- Weighted pipeline = deal amount × probability / 100; probability is clamped to 0–100.
- Payments and expenses use paid/expense dates; invoices use issue date. Missing date values fall back to record creation time where available.
- Outstanding invoices are calculated as invoice amount less all recorded payments for that invoice, floored at zero. This balance uses all recorded payments even if they fall outside the selected invoice issue period.
- Project cash margin includes only payments whose invoice has an explicit project ID and expenses with an explicit project ID. It is not net profit or a complete accrual-accounting measure.
- Currency amounts are never added across different currencies; no FX conversion is performed.
- Staff figures are workload counts, not employee ratings or HR assessments.

## Validation and deployment
- Run backend tests with `pytest -q` from `backend/`.
- Run Python compilation with `python -m compileall -q app tests`.
- No production database migration was required for Phase 12.
- No production data, server, domain, external notification provider or live environment was changed.
- Frontend production build requires installing npm dependencies and was not considered verified if not run in this environment.
