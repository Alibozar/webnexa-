# WEBNEXA — Security & Secrets Audit (Phase 25)

**Branch:** `fix/audit-remediation-2026-12`  
**Audit mode:** Repository-only inspection; no production access or secret rotation.

## Executive summary

The initial audit identified eight security findings. Phases 26–29 have implemented repository-level remediations for SEC-01, SEC-02, SEC-03, SEC-04 and SEC-07. CI evidence is still pending for the newest commits. This remains **not a production security approval**.

## Findings and current status

| ID | Severity | Finding | Current status / evidence |
|---|---|---|---|
| SEC-01 | High | Backend container ran as root | **Code remediation committed (Phase 26):** dedicated UID/GID 10001 and Docker runtime `USER 10001:10001`; container CI job asserts the configured user. Prior CI run for commit `70549e2` passed. |
| SEC-02 | Medium | Verification request limit was not concurrency-atomic | **Code remediation committed (Phase 27):** PostgreSQL transaction-level advisory lock serializes per-user/channel count-and-create flow. A dedicated concurrent integration test is still recommended. |
| SEC-03 | Medium | JWT issuer/audience were not enforced | **Code remediation committed (Phase 29):** tokens now include `iss` and `aud`; decode requires and validates both with configured issuer/audience. Tests cover mismatches. |
| SEC-04 | Medium | Email confirmation payload was an untyped dictionary | **Code remediation committed (Phase 28):** dedicated Pydantic schema trims and bounds token input and forbids extra fields; schema tests added. |
| SEC-05 | Medium | Production compose injects secrets through environment variables and interpolated DB URL | **Open — Phase 30 documented:** broad `.env` injection into API/worker and password interpolation into `DATABASE_URL` confirmed. See `docs/audits/production-secret-management-audit-030.md`; file-backed secret migration and runtime verification remain outstanding. |
| SEC-06 | Medium | CI dependency installation is not lockfile-reproducible | **Open:** commit and enforce a reviewed npm lockfile, use `npm ci`, and add dependency scanning. |
| SEC-07 | Low | JWT lifetime configuration lacked explicit bounds | **Code remediation committed (Phase 29):** Pydantic validates 5–1440 minutes; tests cover accepted boundaries and out-of-range values. |
| SEC-08 | Low | Security headers / production CORS behavior not fully evidenced | **Open:** verify TLS, HSTS, CSP, frame/content-type/referrer headers and production CORS at the actual ingress. |

## Phase 29 — JWT hardening details

- Added `JWT_ISSUER` and `JWT_AUDIENCE` settings, with stable defaults `webnexa-api` and `webnexa-clients`.
- Newly issued access tokens carry `iss` and `aud`.
- Decode requires `exp`, `iat`, `sub`, `iss`, and `aud`, validates issuer/audience, and continues to restrict the algorithm to HS256.
- Token lifetime is constrained to 5–1440 minutes.
- Added tests for valid tokens, wrong issuer, wrong audience, expired tokens, and lifetime bounds.
- Added both settings to backend and production environment examples.

**Token migration note:** previously issued tokens without `iss` and `aud` will be rejected after this change. Since production deployment has not been performed, the change can be introduced before launch; if any environment has already issued tokens, users must sign in again after rollout.

## Positive controls observed

- Password hashing uses `pwdlib.PasswordHash.recommended()`; password creation enforces at least 12 characters.
- JWT decode restricts the algorithm to HS256 and now requires expiry, issue time, subject, issuer and audience.
- Authenticated requests resolve the subject to a current database user and reject inactive users.
- Permission checks use the current database user's role.
- Login failures are generic and unknown usernames use a dummy password hash.
- Telegram webhook secret comparison uses `hmac.compare_digest`.
- Verification challenge confirmation uses row locking and single-use consumption.
- Environment examples contain placeholders rather than real credentials in the inspected text.

## Items not established by this repository-only audit

- Whether secrets were committed in earlier Git history or leaked in Actions logs.
- Actual production environment values, host permissions, firewall, TLS, reverse proxy, backups or access controls.
- Whether production containers are running and which image digest they use.
- Full dependency vulnerability status and transitive package provenance.
- Production-like concurrency testing for verification rate limits.
- End-to-end tests for authorization/ownership, webhook replay, brute force and file upload scanning.

## Release gate

**NO-GO for production** until remaining medium findings SEC-05 and SEC-06 are remediated or formally accepted, SEC-08 infrastructure evidence is collected, all latest CI workflows pass, and secret-history scanning plus production infrastructure verification are completed. No secrets were printed or rotated. No merge, deployment, DNS or hosting changes were performed.
