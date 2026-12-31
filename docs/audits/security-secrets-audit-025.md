# WEBNEXA — Security & Secrets Audit (Phase 25)

**Branch:** `fix/audit-remediation-2026-12`  
**Audit mode:** Repository read-only inspection; no production access or secret rotation.  
**Scope inspected:** `.env.production.example`, `backend/.env.example`, backend config/security/auth/dependency/permissions/notification-verification modules, backend Dockerfile, docker-compose, CI workflow.

## Executive summary

The inspected code has useful baseline controls: HS256 JWT signing with a minimum 32-character configured secret, required token claims (exp/iat/sub), active-user lookup on authenticated requests, role/permission checks against the current database user, generic login failures, password hashing via pwdlib, login throttling, HMAC comparison for Telegram webhook authentication, and a per-user/channel verification-request limit.

This is **not** a production security approval. Several controls need strengthening and some operational evidence is not available from repository inspection alone.

## Findings

| ID | Severity | Finding | Evidence / impact | Recommended remediation |
|---|---|---|---|---|
| SEC-01 | High | Backend container runs as root | `backend/Dockerfile` does not create or select a non-root runtime user. A process compromise can gain unnecessary container-level privileges. | Add a dedicated unprivileged UID/GID, own only required paths, run Uvicorn/worker as that user; rebuild and test both API and worker. |
| SEC-02 | Medium | Verification request rate limit is not concurrency-atomic | `notification_verification.py` counts recent challenges before inserting a new row. Concurrent requests can all pass the count check. | Enforce atomically using a PostgreSQL advisory/row lock or a dedicated rate-limit table with a unique time bucket; add concurrent integration tests. |
| SEC-03 | Medium | JWT issuer/audience are not enforced | `security.py` requires exp/iat/sub and restricts algorithm to HS256, but does not set or validate issuer/audience. | Define stable issuer and audience values, add them to issued tokens, and require them during decode. Coordinate rollout so existing tokens are handled deliberately. |
| SEC-04 | Medium | Email confirmation payload is an untyped dictionary | `notification_verification.py` accepts `dict[str, str]`; malformed/extra fields and API contract are less strictly controlled. | Add a dedicated Pydantic request model with a bounded token field and extra-field policy; test invalid and oversized payloads. |
| SEC-05 | Medium | Production compose injects secrets through environment variables and interpolated DB URL | `docker-compose.yml` uses root `.env`, `env_file`, and interpolates database credentials into `DATABASE_URL`. Environment variables can be exposed through privileged diagnostics/process inspection. | Prefer Docker secrets or a managed secret store where supported; restrict host file permissions; avoid logging environment; use URL-safe credential handling. |
| SEC-06 | Medium | CI dependency installation is not lockfile-reproducible | `ci.yml` uses `npm install --no-package-lock`; no npm lockfile was observed in the inspected tree. Dependency drift can change builds. | Commit and enforce a reviewed lockfile; use `npm ci`; add dependency and license/security scanning. |
| SEC-07 | Low | JWT token lifetime configuration lacks visible bounds | `jwt_access_token_minutes` is configurable without an explicit positive upper/lower bound in the inspected Settings model. | Validate a safe positive range and add configuration tests. |
| SEC-08 | Low | Security headers / production CORS behavior not fully evidenced | CORS origins are configurable as a comma-separated list; inspected files do not establish the complete edge-proxy headers/TLS policy. | Validate production origins against an allowlist; document and test TLS, HSTS, CSP, frame/content-type/referrer headers at the actual ingress. |

## Positive controls observed

- Password hashing uses `pwdlib.PasswordHash.recommended()`.
- Password creation enforces a minimum of 12 characters.
- JWT decode explicitly allows only HS256 and requires exp, iat, sub.
- Authenticated requests resolve the subject to a current database user and reject inactive users.
- Permission checks use the current database user's role, rather than trusting the token role claim.
- Login failures return a generic authentication error and use a dummy hash for unknown usernames.
- Telegram webhook secret comparison uses `hmac.compare_digest`.
- Verification challenge confirmation uses row locking and single-use consumption.
- Environment examples contain placeholders rather than real credentials in the inspected text.

## Items not established by this repository-only audit

- Whether any real secret was ever committed in earlier Git history or leaked in Actions logs.
- Actual production environment values, host file permissions, firewall, TLS, reverse proxy, backups, or access controls.
- Whether deployed containers are currently running and which image digest they use.
- Full dependency vulnerability status and transitive package provenance.
- End-to-end tests for authorization/ownership, webhook replay, brute force, file upload scanning, and concurrency under production-like load.

## Recommended remediation order

1. SEC-01: non-root backend runtime.
2. SEC-02: atomic verification rate limiting + concurrency tests.
3. SEC-04 and SEC-07: strict request/config validation.
4. SEC-03: issuer/audience with a controlled token migration plan.
5. SEC-05: secret-handling hardening in deployment.
6. SEC-06: lockfile and dependency scanning.
7. SEC-08: verify ingress controls in the actual hosting environment.

## Release gate

**NO-GO for production** until high/medium findings are remediated or formally accepted, tests pass, secret-history scanning is completed, and production infrastructure controls are independently verified. No secrets were printed or rotated during this audit. No deployment, merge, DNS, or hosting changes were performed.
