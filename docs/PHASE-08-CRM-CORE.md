# Phase 08 — CRM Core

## Scope and delivered work
The CRM backend foundation has been added to the existing FastAPI application without replacing the earlier lead-intake or authentication modules.

- Client records: name, company, email, phone and internal notes.
- Lead pipeline: new, contacted, qualified, proposal, won and lost.
- Lead assignment to an active team user and optional client linkage.
- Lead filtering by status and assignee, with bounded pagination.
- Activity timeline records for notes, calls, emails, meetings and status-change notes, attributed to the authenticated team member.
- CRM dashboard counts: total, new, active, won and lost leads, plus clients.
- CRM routes use existing LEADS_READ and LEADS_WRITE permissions.
- Alembic migration 0003_crm_core follows 0002_create_users.
- Existing public lead intake remains available separately.

## API endpoints
- GET /api/v1/crm/leads
- PATCH /api/v1/crm/leads/{lead_id}
- GET /api/v1/crm/clients
- POST /api/v1/crm/clients
- POST /api/v1/crm/activities
- GET /api/v1/crm/activities?lead_id={uuid} or ?client_id={uuid}
- GET /api/v1/crm/dashboard

## Access control notes
Sales users see only leads assigned to their account in lead listing and dashboard, and cannot assign leads to other users. Sales activity reads are limited to leads assigned to them; client-level activity reads are denied to sales until client ownership is modelled. Managers and roles with the relevant lead permissions can use the wider CRM endpoints. Client list currently follows the existing LEADS_READ permission, so a dedicated client permission and per-client ownership model remain necessary before storing sensitive customer data.

## Verification and limitations
- Source files and migration were committed to the GitHub main branch and must still be exercised in a configured local test environment.
- Pytest, Alembic migration execution, PostgreSQL integration, API runtime checks and authorization integration tests were not run in this environment.
- No production database, hosting, DNS or external service was accessed.
- Public lead intake still needs rate limiting, CAPTCHA/bot controls and abuse monitoring.
- No client deduplication/merge, import/export, reminders, SLA automation, automatic activity events or advanced analytics.
- Treat this as a development foundation, not production-ready CRM software.

## Next phase
Phase 09: project and work-order management, including project lifecycle, ownership, milestones, and controlled conversion/linkage from won leads and clients.
