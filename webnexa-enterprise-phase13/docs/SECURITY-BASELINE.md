# WEBNEXA — Security Baseline (Phase 5)

## Implemented in this phase
- Admin passwords are verified with Argon2id; plaintext `ADMIN_PASSWORD` is no longer used.
- Admin access tokens are HMAC-SHA256 signed and include issuer, audience, issue time, expiry and `super_admin` role claims.
- Token lifetime defaults to 30 minutes.
- Admin login attempts are throttled per client IP in the current single-process implementation.
- API responses include baseline browser security headers.
- Production startup rejects weak/missing token secrets, missing Argon2id hashes and wildcard/empty CORS configuration.
- Production startup no longer creates database tables automatically.

## Configure local admin credentials
1. Copy `backend/.env.example` to `backend/.env`.
2. Generate a password hash:
   `python -c "from argon2 import PasswordHasher; print(PasswordHasher().hash('YOUR-UNIQUE-PASSWORD'))"`
3. Put the resulting `$argon2id$...` string in `ADMIN_PASSWORD_HASH`.
4. Generate a token secret:
   `python -c "import secrets; print(secrets.token_urlsafe(48))"`
5. Put it in `ADMIN_TOKEN_SECRET`. Do not commit `.env`.

## Important production limitations
This is a security baseline, not a completed production security certification.
- Login throttling is process-local. Use Redis and/or Cloudflare WAF rate limiting before multi-worker/multi-instance deployment.
- `super_admin` is the only role so far; fine-grained RBAC, staff accounts, MFA and approval workflows remain outstanding.
- Browser token storage is still sessionStorage in the current frontend. A production deployment should move to secure HttpOnly, SameSite cookies with CSRF protections.
- Token revocation, password reset, account lockout, security event audit trail and secret rotation workflows remain outstanding.
- Alembic migrations, dependency scanning, penetration testing, backup/restore drills and monitoring remain outstanding.
- Reverse-proxy trusted IP configuration is not implemented; do not assume request.client.host is the end-user IP behind an arbitrary proxy.

## Validation
Static source checks are included in the delivery. Runtime tests and a full Next.js production build must be run in a configured environment before release.
