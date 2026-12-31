# Phase 6 — RBAC, audit trail and migrations

## RBAC permission matrix
- `super_admin`: all dashboard, leads, content, users-management and audit permissions.
- `manager`: dashboard, leads, content read/create/update, audit read.
- `editor`: content read/create/update.
- `sales`: dashboard and lead read/update.

Current configuration supports one configured administrator identity via `ADMIN_EMAIL`, `ADMIN_PASSWORD_HASH` and `ADMIN_ROLE`. This phase enforces role permissions in API dependencies; it does not yet provide staff user provisioning or separate per-user credentials. Do not issue staff accounts by changing the single shared admin config.

## Audit trail
Lead status changes and CMS create/update/delete actions write metadata to `audit_logs`. Passwords, tokens and lead message contents are intentionally excluded. Read endpoint: `GET /api/v1/admin/audit-logs` (requires `audit:read`).

## Alembic
- Alembic configuration, environment and initial schema revision added.
- Fresh database initialization: `cd backend && alembic upgrade head`.
- Production deployments must take a backup and rehearse the migration against a staging copy first.
- The initial revision uses SQLAlchemy metadata creation for a clean initial database. Existing installations need a separately reviewed baseline/stamping procedure; do not blindly run this migration against an existing database.

## Not yet complete
Separate staff accounts, MFA, secure HttpOnly cookie sessions, token revocation, Redis-backed rate limiting, audit log retention/export, and independent security review remain pending.
