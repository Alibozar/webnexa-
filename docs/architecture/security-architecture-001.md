# WEBNEXA Security Architecture
**Document ID:** SEC-ARCH-001  
**Status:** Architecture proposal based on source inspection  
**Repository:** Alibozar/webnexa-  
**Branch:** fix/audit-remediation-2026-12

## 1. Purpose and scope
Defines the security baseline for WEBNEXA as it evolves from a FastAPI modular monolith toward independently deployed services. It distinguishes controls observed in source from target requirements. It is not a penetration-test report.

## 2. Current-state evidence
Observed in the inspected branch:
- `backend/app/core/security.py` uses `pwdlib.PasswordHash.recommended()`; password creation rejects passwords shorter than 12 characters.
- Access tokens are JWTs signed with HS256 and contain `sub`, `role`, `iat`, and `exp`. The signing secret must be configured and at least 32 characters. Default configured lifetime is 30 minutes.
- `backend/app/api/routes/auth.py` performs dummy password verification for unknown usernames, returns a generic login error, and invokes login-throttle service functions.
- `backend/app/core/permissions.py` defines permissions for owner, admin, manager, sales, developer, accountant, and client.
- User records include `is_active`, `is_superuser`, and optional `client_id`.
- Notification verification requests are limited to three per user/channel in a 15-minute window by counting recent DB challenges. The inspected check is not shown to be atomic under concurrent requests.
- Telegram webhook authentication checks `X-Telegram-Bot-Api-Secret-Token` using constant-time `hmac.compare_digest`.
- Settings are environment-based. Inspected defaults include an empty JWT secret and a development database URL; production must override development defaults.

These observations do not prove every route enforces authorization correctly.

## 3. Security objectives
1. Confidentiality of client, project, financial, and document data.
2. Integrity of users, projects, quotes, invoices, payments, and documents.
3. Availability against brute force, abuse, and resource exhaustion.
4. Accountability through attributable audit records.
5. Least privilege for every actor and service.

## 4. Target security architecture

### 4.1 Identity and authentication
- Store password hashes only; never log plaintext passwords.
- Retain a minimum password length of 12 characters and the maintained password-hashing implementation.
- Keep access tokens short-lived. The current default is 30 minutes; approve the production value explicitly.
- Refresh-token support is not evidenced in the inspected implementation. If introduced, require rotation, hashed server-side storage, device/session metadata, revocation, reuse detection, and logout invalidation.
- Define session invalidation after password reset, account disablement, role change, or suspected compromise. Immediate revocation of current stateless JWTs is not evidenced.
- Require MFA for owner/admin and privileged finance operations as a target control.
- Apply rate limits to login, password reset, verification, and sensitive write endpoints.

### 4.2 JWT validation and signing
- Pin the accepted algorithm; never trust an algorithm selected by an untrusted token header.
- Validate signature, expiration, issued-at, subject format, and future issuer/audience claims where configured.
- Do not rely on a JWT role claim alone for high-impact authorization. Resolve active user state and permissions server-side, or use a carefully designed short-lived authorization cache.
- Keep signing secrets outside source control. Use high-entropy secrets, controlled access, rotation procedures, and separate values per environment.
- For independent services, prefer asymmetric signing with documented key IDs/JWKS distribution or a trusted gateway-to-service identity mechanism. Avoid distributing a shared signing secret to every service without threat review.

### 4.3 Authorization and resource ownership
- Enforce authorization on every API operation, not only in the frontend or gateway.
- Apply role/permission checks and object-level ownership checks to prevent BOLA/IDOR.
- Scope client queries to the authenticated user's `client_id`; never trust a client ID supplied only in request data.
- Enforce project ownership/assignment rules for internal staff where required.
- Return 404 for out-of-scope resources where this reduces enumeration; use 403 where appropriate.
- Validate client/project/quote/invoice/payment/document relationships before writes.
- Review the broad `owner` and `admin` grants: both currently receive all enumerated permissions. Protect superuser behavior with explicit audited policy.

### 4.4 API and input security
- Use typed request schemas and strict validation; avoid unbounded generic dictionaries for security-sensitive payloads.
- Enforce request-size, pagination, upload-size, content-type, and server-side MIME/content inspection limits.
- Use parameterized ORM/database operations; never concatenate untrusted SQL.
- Prevent mass assignment by explicitly selecting writable fields.
- Apply CSRF protection if browser authentication uses cookies; bearer-token flows still require XSS and token-storage protections.
- Configure CORS with an explicit production allowlist; do not combine wildcard origins with credentials.
- Enforce HTTPS/TLS at the edge and secure internal service transport.
- Add security headers at the web edge, including HSTS when HTTPS is guaranteed, CSP, frame restrictions, and content-type sniffing protection.
- Restrict or disable production API documentation and debug surfaces according to deployment policy.

### 4.5 Webhooks and notifications
- Keep webhook secrets in secret storage and rotate them.
- Verify provider signatures/secrets before processing payloads; use constant-time comparison for secret values.
- Validate payload shape, size, timestamps, and replay/idempotency where supported.
- Store verification tokens only as digests, enforce expiry and single use, and never log raw tokens.
- Make rate-limit enforcement atomic or use a shared rate-limit store to prevent concurrent-request bypass.
- Do not expose verification tokens in analytics, logs, referrers, or error traces.

## 5. Data protection
Classification:
- Public: approved service descriptions and marketing content.
- Internal: operational configuration and non-public business processes.
- Confidential: client contact details, project records, contracts, and correspondence.
- Restricted: passwords, access tokens, webhook secrets, and sensitive authentication artifacts.

Controls:
- Encrypt traffic in transit and databases, backups, and object storage at rest using managed keys where available.
- Restrict production data access by role and record privileged access.
- Define retention/deletion schedules for leads, clients, projects, documents, audit events, and backups.
- Redact secrets, authorization headers, passwords, and verification tokens from logs.
- Use synthetic or anonymized data in development and tests.
- Define lawful basis, privacy notice, access/correction/deletion workflow, and incident response before production personal-data processing.

## 6. Audit logging and monitoring
Record successful/failed login, throttling, password reset, MFA changes, user/role changes, permission denials, sensitive reads/exports, finance state transitions, document access/download, webhook failures, and administrative actions.

Each event should include timestamp, actor ID where known, action, target type/ID, outcome, request/correlation ID, and minimized source context. Never include credentials or raw tokens.

Audit records should be append-only for application roles, access-controlled, retained under policy, and monitored for unusual patterns. A centralized immutable audit pipeline was not established by this source inspection.

## 7. Backup and disaster recovery
- Encrypt automated database backups and object-storage backups; enable versioning where appropriate.
- Separate backup credentials and access policies from application credentials.
- Run periodic restore drills and retain evidence.
- Define RPO/RTO per service before production; values remain open decisions and must not be guessed.
- Document recovery order for identity, database, object storage, messaging, and application services.

## 8. Threat and control matrix
| Threat | Required control | Verification |
|---|---|---|
| Credential stuffing/brute force | Account/IP-aware throttling, privileged MFA | Repeated-login tests and alert review |
| BOLA/IDOR | Server-side object ownership checks | Cross-user and cross-client tests |
| Stolen JWT | Short expiry, secure transport/storage, revocation strategy | Expiry and revoked-session tests |
| Privilege escalation | Server-side RBAC, protected role assignment | Role matrix and mass-assignment tests |
| Injection | Schema validation and parameterized queries | SAST and injection tests |
| Malicious uploads | Size/type/content validation, malware scanning, isolated storage | Polyglot and oversized-file tests |
| Webhook replay/spoofing | Secret/signature validation, expiry, idempotency | Invalid-signature and replay tests |
| Secret leakage | Secret manager, log redaction, rotation | Repository scan and log inspection |
| Data loss | Encrypted backups and restore drills | Scheduled restore evidence |
| Service compromise | Least privilege, network segmentation, service identity | Configuration and penetration tests |

## 9. Security acceptance criteria
Before production approval:
1. Every protected route has explicit authentication and authorization tests.
2. Cross-client and cross-project access attempts are denied.
3. Login, verification, and sensitive endpoints have tested abuse limits.
4. JWT expiry, invalid signature, malformed subject, and disabled-user behavior are tested.
5. Privileged user and role changes are audited.
6. Upload validation includes content inspection and safe storage.
7. Secrets are absent from repository history, logs, and client bundles.
8. TLS, CORS, security headers, database access, and backup encryption are verified in deployment.
9. Restore drills and incident-response exercises are documented.
10. Critical/high findings are closed or explicitly risk-accepted.

## 10. Open decisions
- Production token lifetime and session-revocation approach.
- MFA provider and rollout policy.
- Centralized audit storage and retention duration.
- Object-storage provider, malware scanning, and encryption-key ownership.
- Rate-limit backend and atomic enforcement.
- RPO/RTO and backup retention.
- Production CORS domains, TLS termination, and security-header policy.
- Applicable privacy/legal review and incident-notification workflow.

## 11. Implementation boundary
This commit adds architecture documentation only. It does not implement MFA, refresh tokens, centralized audit storage, key rotation, malware scanning, backup automation, gateway enforcement, or independent microservices. These require separately scoped code, infrastructure changes, tests, and approval.
