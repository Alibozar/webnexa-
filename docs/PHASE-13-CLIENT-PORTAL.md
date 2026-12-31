# Phase 13 — Client Portal Foundation

## Delivered
- Added a dedicated `client` role with isolated client-portal permissions.
- Added nullable User.client_id linkage to associate portal users with one client account.
- Added owner/admin-only portal account creation. Passwords are Argon2 hashed; the API does not return the password.
- Added client-scoped project listing, work-order listing, sent/accepted contract listing, and project comments.
- Every portal project endpoint scopes project lookup by both project ID and the authenticated user's client ID; out-of-scope project IDs return 404.
- Added portal_comments table and migration 0008_client_portal.

## API
- POST /api/v1/portal/users
- GET /api/v1/portal/me/projects
- GET /api/v1/portal/projects/{project_id}/orders
- GET /api/v1/portal/projects/{project_id}/contracts
- GET /api/v1/portal/projects/{project_id}/comments
- POST /api/v1/portal/projects/{project_id}/comments

## Important limitations
- Portal account provisioning is administrative and uses a password supplied by an authorized staff member. A secure invitation/reset flow and MFA are not implemented.
- No browser frontend portal is included in this backend phase.
- No file upload or download is implemented. Secure object storage, malware scanning, file type/size validation, signed download URLs, retention and access audit must be designed before documents can be exchanged.
- Contract responses expose stored contract text for sent/accepted records; no PDF renderer or cryptographic signature integration exists.
- Comment moderation, attachments, notifications and read receipts are not implemented.
- No production data or services were accessed.

## Verification
Source and migration files were reviewed after commit. Automated tests, PostgreSQL migrations, cross-client isolation integration tests and API runtime were not executed. Treat this as a backend foundation, not a production-ready customer portal.
