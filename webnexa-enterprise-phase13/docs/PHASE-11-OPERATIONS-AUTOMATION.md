# WEBNEXA — Phase 11: Enterprise Operations & Automation

## Delivered
- Operations overview: open leads, active/overdue projects, overdue tasks, tasks due within seven days, and queued notifications.
- Sales pipeline summary grouped by stage AND currency, avoiding accidental aggregation across UZS/USD/EUR.
- Lead-to-client conversion endpoint with optional deal creation and a duplicate-conversion guard.
- `crm_client_id` link stored on the lead after conversion.
- Active employee directory for task assignment; only public staff fields are exposed.
- Task assignment endpoint validates that the assigned employee is active.
- Workflow event records for project creation, task creation, task assignment, lead conversion and notification queue events.
- Notification outbox for email and Telegram message intents.
- Operations dashboard UI and task assignee selector in CRM.
- Migration `0005_operations_automation.py`.

## API routes
- `GET /api/v1/admin/operations/overview`
- `GET /api/v1/admin/operations/notifications`
- `POST /api/v1/admin/operations/notifications`
- `POST /api/v1/admin/leads/{lead_id}/convert`
- `PATCH /api/v1/admin/crm/tasks/{task_id}/assignment`
- `GET /api/v1/admin/crm/assignees`

All routes require an authenticated administrator and `crm:read` or `crm:manage` permission as appropriate.

## Notification delivery boundary
Notifications are queued locally only. No email or Telegram messages are transmitted. A production worker, provider credentials, retries, delivery receipts, rate limits, bounce handling, secret storage and operator approval are still required before enabling real delivery. Telegram recipient identifiers must be verified before sending.

## Validation and limitations
- Backend tests: 14 passed (after phase 11 additions; two FastAPI startup deprecation warnings remain).
- Python compileall: passed.
- Frontend production build/browser testing not run because `node_modules` is unavailable in the workspace.
- Alembic migration was created but not applied to any database.
- Existing migrations `0001` through `0004` need a dedicated review because the initial migration uses `Base.metadata.create_all`; no migration has been applied in this phase.
- No external integration, deployment, domain purchase or live financial operation was performed.
