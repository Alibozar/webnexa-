# WEBNEXA CRM & CMS integration — Stage 4

## Implemented
- Public published-content endpoint: `GET /api/v1/content?kind=service|portfolio|blog`.
- Draft content is excluded from the public endpoint.
- Admin content studio at `/admin/content`.
- Admin can create, edit, publish/unpublish (draft/published), filter and delete service, portfolio and blog entries.
- Admin token is passed from the admin login to sessionStorage for same-tab session sharing; it expires server-side after one hour.
- Admin dashboard links to the Content Studio.
- Existing lead inbox and status pipeline remain available in the admin dashboard.

## CRM boundary
The current WEBNEXA CRM foundation is the native lead inbox, lead statuses and dashboard API. No external CRM provider has been connected because no provider, account authorization or API contract has been supplied. No external messages are sent.

## Production requirements
- SessionStorage bearer token is an MVP convenience, not a hardened enterprise session strategy. Prefer secure, HttpOnly, SameSite cookies behind HTTPS, CSRF protection, session revocation and MFA.
- Add RBAC, login throttling, security audit trail and password hashing with a managed identity provider or Argon2id.
- Use Alembic migrations, Redis-backed throttling, Cloudflare Turnstile and structured logs.
- Add rich text sanitization and image/file upload validation before allowing arbitrary HTML or uploads.
- Connect public frontend sections to the published content API and add pagination/cache invalidation.
- Add full automated integration and browser tests before deployment.
