# Phase 23 — Authentication Security Gap Analysis

Date: 2026-12-31
Branch reviewed: `main`

## Scope
Reviewed the current FastAPI authentication route, user model, auth schemas, and password/JWT helpers. This is a source review only; no production system or database was accessed.

## Verified current controls
- Password hashing uses `pwdlib` with the recommended Argon2 configuration.
- Password verification runs in a threadpool rather than blocking the async event loop.
- Unknown usernames use a dummy password hash, reducing username-enumeration timing differences.
- Password creation requires at least 12 characters.
- JWT access tokens have an expiry and require `sub`, `iat`, and `exp` claims on decode.
- JWT signing refuses a missing or short secret.
- Inactive accounts cannot obtain an access token.
- Team user creation requires the users-write permission and an owner/superuser check.

## Release-blocking gaps
1. **No login throttling / lockout:** `POST /auth/token` has no persistent attempt counter, IP/account rate limit, or cooldown. A process-local limiter is not an acceptable production fix for a multi-worker deployment.
2. **No refresh-token lifecycle:** only access tokens are issued. There is no refresh rotation, reuse detection, or revocation.
3. **No password recovery:** no expiring, single-use password-reset challenge or recovery workflow.
4. **No MFA:** no second factor or recovery-code lifecycle.
5. **No session inventory/revocation:** existing JWTs remain valid until expiry, including after password change or account disablement unless authorization checks independently reject the account.
6. **No durable auth audit trail:** failed logins, successful logins, account changes, and security-sensitive events are not written to a dedicated audit stream.
7. **No verified-email enforcement at login:** the user model has `email_verified_at`, but the login path does not require it. Whether this is required should be decided as a business policy before enforcement.

## Safe implementation sequence
1. Add a PostgreSQL-backed, atomic login attempt store with normalized account key plus HMAC-protected client address; configure trusted proxy handling explicitly. Apply a generic response and bounded cooldown to avoid account enumeration and brute force. Add tests for concurrency, expiry, and forwarded-IP spoofing.
2. Add opaque refresh tokens stored only as hashes, rotation on every refresh, reuse detection, family revocation, and logout/revoke endpoints.
3. Add single-use, short-lived password-reset challenges; never log or return raw tokens.
4. Add MFA enrollment, challenge, recovery codes, and mandatory policy for privileged roles.
5. Add append-only security audit events with actor, action, outcome, timestamp, and correlation ID; avoid storing passwords, raw tokens, or unnecessary personal data.
6. Add integration tests and migration upgrade/downgrade tests before any deployment.

## Required configuration / operational controls
- Secrets must come from a managed secret store or protected environment; never commit them.
- Enforce HTTPS at the trusted edge.
- Define trusted proxy IP ranges before trusting `X-Forwarded-For`.
- Monitor login failure rates, lockout rates, refresh-token reuse, and abnormal credential activity.
- Define retention and access rules for security audit events.

## Verification status
- Source files reviewed: `backend/app/api/routes/auth.py`, `backend/app/models/user.py`, `backend/app/schemas/auth.py`, `backend/app/core/security.py`, `backend/app/core/config.py`.
- Automated tests: **not run** in this review.
- PostgreSQL migration tests: **not run**.
- Live login/refresh/recovery flows: **not tested**.
- Production deployment: **not performed**.

## Conclusion
The current password hashing and access-token foundation is a useful baseline, but authentication is **not production-hardened**. The next code change should be the persistent login throttling/lockout mechanism, after confirming the current Alembic head and database model registration. Avoid adding an in-memory-only limiter and presenting it as production security.
