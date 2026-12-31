# Phase 8 — CRM Sales & Project Management

## Delivered
- CRM client directory with company/contact details and acquisition source.
- Sales opportunity records with pipeline stage, amount, currency, probability, owner and expected close date fields.
- Project records with client/deal association, budget, status and schedule fields.
- Task records with project, status, priority, assignee and due date.
- Authenticated API endpoints under `/api/v1/admin/crm/`.
- Role permissions: super_admin and manager can manage CRM; editor and sales can read CRM. (Sales can still manage legacy lead status through leads:update.)
- Audit log entries for CRM create/update actions.
- Initial CRM UI at `/admin/crm`.

## API
- GET/POST `/api/v1/admin/crm/clients`
- GET/POST/PATCH `/api/v1/admin/crm/deals`
- GET/POST/PATCH `/api/v1/admin/crm/projects`
- GET/POST/PATCH `/api/v1/admin/crm/tasks`

## Important scope limits
- Existing public lead form is not yet automatically converted into a CRM client/deal.
- Deal/project/task edit controls and deletion are not yet present in the UI (API supports update for deals/projects/tasks).
- No quotes, contracts, invoices, payment gateway, accounting ledger or tax reports yet.
- Assignment IDs are stored and validated, but assignment-specific visibility and notifications are not implemented.
- Dates are stored as ISO date strings; timezone-aware scheduling and calendar integration remain pending.
- Monetary amounts are integer minor units as supplied by user; currency-specific decimal conventions and FX conversions are not implemented.
