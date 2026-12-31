# Phase 09 — Project & Work Order Management

## Delivered
- Persistent projects linked to a required client and optionally to a won lead.
- Project owner, lifecycle status, description, start date and due date.
- Project tasks with title, description, assignee, due date and task status.
- Project list filters and bounded pagination.
- Create and update project endpoints with manager-only project creation and scoped developer updates.
- Task create, list and update endpoints.
- Validation that a project created from a lead can only use a lead in the won stage and that linked client references agree.
- Alembic migration 0004_project_management chained after 0003_crm_core.

## API
- GET /api/v1/projects
- POST /api/v1/projects
- PATCH /api/v1/projects/{project_id}
- GET /api/v1/projects/{project_id}/tasks
- POST /api/v1/projects/{project_id}/tasks
- PATCH /api/v1/projects/{project_id}/tasks/{task_id}

## Lifecycle values
Project: planned, active, on_hold, completed, cancelled.
Task: todo, in_progress, blocked, done, cancelled.

## Access-control behaviour
- Project creation is limited to owner/admin/manager.
- Developers can see and update status only for projects they own; task changes are scoped to their project or assigned task.
- Manager roles can assign project owners and task assignees.
- Sales retains project read permission from the existing role matrix.
- Finance data and billing are not included in this phase.

## Verification status and limitations
- New code and documentation were committed to GitHub main and source read-back is being used to verify the repository state.
- Pytest, PostgreSQL migration, API integration tests and runtime checks were not executed in this environment.
- Project/task permissions need integration tests and a review of the role-to-project visibility policy before production.
- No production database, hosting, DNS or external services were accessed.
- No milestone/dependency graph, timesheets, file attachments, client portal, invoicing, budget tracking, notifications or SLA automation yet.

## Next phase
Phase 10: finance and billing foundations — quotations, invoices, payment records, project budgets and finance-scoped permissions, reusing the existing financial/outbox modules after a compatibility audit.
