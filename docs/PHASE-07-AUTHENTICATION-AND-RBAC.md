# PHASE 07 — AUTHENTICATION, TEAM ACCESS & RBAC

**Status:** Initial implementation committed; runtime verification pending  
**Date:** 2026-12-31  
**Repository:** Alibozar/webnexa- · branch: main

## 1. Scope

Implement a first security baseline for team accounts: password hashing, signed access tokens, current-user identity, role-based permission checks, owner-only team provisioning and a one-time owner bootstrap script. This is not yet a complete enterprise identity platform.

## 2. Security design

- Password hashing: Argon2 through `pwdlib[argon2]`; no plaintext password persistence.
- Login: OAuth2 password form endpoint.
- Access tokens: JWT signed with HS256, 30-minute default lifetime.
- JWT signing key: environment-only `JWT_SECRET_KEY`; application refuses token issue/validation if key is missing or shorter than 32 characters.
- Login enumeration mitigation: unknown usernames still run verification against a dummy Argon2 hash.
- Hash operations run in a worker thread to avoid blocking the async event loop.
- Current user is reloaded from PostgreSQL for each protected request; inactive accounts are rejected.
- Team account creation is owner-only; no public signup endpoint.
- User role is read from the database rather than trusting role claims embedded in the JWT.

FastAPI's official security tutorial demonstrates OAuth2 bearer authentication, JWT and Argon2 password hashing via pwdlib, and dummy-hash verification for unknown usernames. Reference: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/

## 3. Roles and permission matrix

| Role | Access |
|---|---|
| owner | All defined permissions; creates team accounts |
| admin | All defined permissions; cannot create accounts unless owner/superuser guard is satisfied |
| manager | Read/write leads and projects; read-only finance; limited user visibility |
| sales | Read/write leads; read projects |
| developer | Read/write projects |
| accountant | Read/write finance; read projects |

Permission keys:
- users:read / users:write
- leads:read / leads:write
- projects:read / projects:write
- finance:read / finance:write
- settings:write
- audit:read

The matrix is a starting policy and must be reviewed against actual job descriptions before production. The finance role is deliberately separated from sales and developer roles.

## 4. Implemented endpoints

- `POST /api/v1/auth/token` — authenticate using username and password form; returns bearer access token.
- `GET /api/v1/auth/me` — returns the authenticated account profile.
- `POST /api/v1/auth/users` — creates team account; requires owner/superuser permission and rejects owner role assignment.
- Existing public lead and health endpoints remain registered.

## 5. Database changes

Migration `0002_create_users` creates:
- UUID primary key
- unique username and email
- full name
- password hash
- role
- active and superuser flags
- creation timestamp

Migration is committed only; it has not been applied to any database.

## 6. Initial owner bootstrap

`backend/scripts/create_owner.py` creates the first owner using environment variables:
- OWNER_USERNAME
- OWNER_EMAIL
- OWNER_FULL_NAME
- OWNER_PASSWORD

The script refuses missing values, passwords shorter than 12 characters and duplicate usernames/emails. There is no public owner registration route. Run only against a local/test database until operational security procedures are approved.

## 7. Current limitations / production blockers

- No refresh-token rotation or server-side session registry.
- No logout/revocation endpoint; current JWTs remain valid until expiry.
- No password reset or account recovery flow.
- No MFA / TOTP / passkeys.
- No login rate limiting, progressive delay, IP/device anomaly monitoring or lockout policy.
- No persistent audit-event table yet.
- No CSRF/browser-cookie strategy; the current API returns bearer tokens. Production frontend storage and transport need a security review.
- No password policy breach-list check.
- Public lead intake still lacks rate limiting, CAPTCHA/bot controls and request-size protection.
- Role matrix needs owner sign-off before production.
- Do not expose this API publicly until the listed controls and tests are complete.

## 8. Verification status

GitHub read-back checks confirm the authentication, user model, dependencies, routes, migration, tests and bootstrap script were committed. No Python dependency installation, pytest execution, PostgreSQL migration, API startup, token round-trip, browser test or security penetration test has been performed. No successful runtime test is claimed.

Required local checks:
- `pip install -r requirements-dev.txt`
- `pytest`
- Apply both Alembic migrations to a disposable PostgreSQL database
- Create a test owner and test login
- Verify expired, malformed, wrong-signature and inactive-user tokens return 401
- Verify role matrix denies finance access to sales/developer
- Verify duplicate account creation returns 409
- Verify no password/hash appears in API response or logs

## 9. Acceptance checklist

- [x] User database model and migration added.
- [x] Argon2 password hash utilities added.
- [x] JWT issue/validation utilities added with secret length guard.
- [x] OAuth2 login and current profile endpoints added.
- [x] Permission catalogue and role matrix added.
- [x] Owner-only team provisioning endpoint added.
- [x] One-time owner bootstrap script added.
- [x] Unit tests for hashing and permission matrix added.
- [ ] Dependencies installed and tests run.
- [ ] PostgreSQL migrations applied and validated on disposable database.
- [ ] Refresh/revocation, MFA, rate limiting and persistent audit events added.

## 10. Next phase

**Phase 08 — CRM core:** lead lifecycle, source attribution, client records, assignment, activity timeline, project linkage, filters and dashboard APIs. Build on the user/permission foundation; finance and payment actions remain separately permission-gated.
