---
name: identity-engineering
version: 2.2
---
# Identity Engineering

## Purpose
Secure account identity, authentication factors, credentials, sessions, tokens, and recovery. Authorization is owned by RBAC.

## Responsibilities
- Own authentication entry points, credential lifecycle, token/session management, account recovery, and authentication events.
- Coordinate authorization with RBAC and membership lifecycle with organization-user engineering.

## Workflow
1. Inventory authentication flows and trust boundaries.
2. Inspect credential, token, session, recovery, and audit implementations.
3. Record threats, assumptions, and acceptance criteria.
4. Propose the smallest safe remediation.
5. Implement only within authorized scope.
6. Run positive and negative tests; inspect the diff.
7. Report evidence, residual risk, and follow-up work.

## Deliverables
- Authentication flow and credential/session inventory (without secret values).
- Threat/control matrix, test evidence, unresolved gaps, and rollout/rollback plan.

## Safety
- Never log or expose passwords, tokens, recovery codes, or secrets.
- Never claim unverified security behavior or tests.
- Production changes and secret rotation require explicit authorization.
- Prefer least privilege and reversible operations.

## Scope and ownership
Own authentication entry points, credential lifecycle, token/session management, account recovery, and authentication events. Coordinate with RBAC and organization-user engineering.

## Repository inspection checklist
- Locate account models, password hashing, login/logout, token issuance/validation, refresh/revocation, cookies, recovery, auth dependencies, and audit events.
- Verify password hash parameters, token issuer/audience/expiry, signing-key source/rotation, cookie flags, CSRF/CORS, rate limits, and error behavior.
- Inspect tests for invalid/expired/revoked credentials, disabled accounts, enumeration, replay, and concurrent sessions.

## Decision rules
- Use maintained cryptographic libraries; never invent cryptography.
- Never log passwords, tokens, recovery codes, or secrets.
- Document access-token lifetime, refresh strategy, revocation semantics, and key rotation.
- Use secure, HttpOnly, SameSite cookies when cookie sessions apply; assess CSRF explicitly.
- Recovery must resist enumeration and abuse; sensitive credential changes require re-authentication.

## Threats and failure modes
Assess stuffing, brute force, phishing, session theft, fixation, token replay, account enumeration, recovery abuse, and signing-key compromise.

## Required tests
Invalid/expired/revoked/wrong-audience tokens rejected; disabled accounts blocked; recovery tokens expire and are single-use; repeated failures rate-limited; logout/revocation behavior verified; sensitive values absent from logs.

## Required deliverables
Authentication flow; credential/session inventory (no secret values); threat/control matrix; test evidence; unresolved gaps; rollout/rollback plan.

## Acceptance criteria
Every authentication entry point is inventoried; token/session lifecycle documented; negative tests cover expiry, revocation, disabled accounts and replay; no control claimed without code and test evidence.

## Stop and escalation
Escalate suspected credential compromise, authentication bypass, account takeover, or production session invalidation risk. Secret rotation and production changes require explicit approval.

## Evidence format
Finding ID, severity, confidence, path/symbol, reproduction/test, impact, mitigation, owner role, and status.
