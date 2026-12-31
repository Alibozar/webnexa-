# WEBNEXA Admin & CMS foundation

## Implemented in this stage
- Admin login endpoint with HMAC-signed, one-hour bearer token.
- Admin-only dashboard metrics.
- Admin-only lead list and lead status updates.
- Content model for service, portfolio and blog records.
- Admin-only content list/create/update/delete API.
- Initial Next.js admin console at `/admin` with login, KPI cards, enquiries table and status editing.

## Required before any production use
- Set unique `ADMIN_PASSWORD` and a cryptographically random `ADMIN_TOKEN_SECRET` in backend `.env`.
- Add persistent server-side sessions/revocation, MFA, login throttling and security event logging.
- Replace automatic table creation with Alembic migrations.
- Add CSRF-safe cookie session strategy if moving away from bearer token, and avoid persistent browser storage for admin tokens.
- Add visual content editor and public content rendering.
- Add role-based permissions beyond the single admin role.
- Add Redis rate limiting, Turnstile, backups, monitoring and HTTPS.
- Run full dependency audit, integration tests and security review.

The included admin token is held in page memory only and expires after one hour. No production credentials are supplied.
