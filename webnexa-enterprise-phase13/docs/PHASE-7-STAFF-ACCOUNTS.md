# Phase 7 — Individual staff accounts

## Delivered
- `admin_users` table with unique email, Argon2id password hash, role and active flag.
- Admin login now authenticates against the database.
- Signed access tokens carry the user ID and role.
- Every authenticated request checks the current database user and active status; disabling an account invalidates its token on the next request.
- Super-admin-only endpoints to list, create, enable and disable staff accounts.
- Team UI at `/admin/users`.
- Account creation and disable actions are written to audit log.

## Bootstrap
Run from `backend/`:
`python create_admin.py`
The script prompts for email, full name and password. It does not contain a default password.

## Roles
- `super_admin`: all configured permissions.
- `manager`: dashboard, leads and content create/update, audit read.
- `editor`: content read/create/update.
- `sales`: dashboard and lead read/update.

## Boundaries
- No separate HR department/position directory, invitation email, password reset/change screen, MFA or account recovery flow yet.
- Password is entered by a super administrator during creation; use a secure channel to deliver initial credentials.
- Existing deployments must back up and review migration state before applying Alembic. The migration does not alter a live database in this delivery.
- UI access is gated by API authorization; hiding a navigation link is not considered a security boundary.
