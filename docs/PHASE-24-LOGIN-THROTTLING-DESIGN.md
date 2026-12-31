# Phase 24 — Login Throttling Implementation Design

Date: 2026-12-31

## Decision
Use PostgreSQL as the shared source of truth for login attempt throttling. Do not use process-local dictionaries or in-memory counters in a multi-worker deployment.

## Threat model
- Password guessing against a known username.
- Distributed requests against one account from multiple workers.
- Username enumeration through different error messages or materially different response paths.
- Spoofed `X-Forwarded-For` values.
- Accidental permanent lockout caused by attacker-generated failures.

## Proposed policy (initial defaults; must be configurable)
- Count failures by normalized username key and client network identity.
- Use a rolling 15-minute window.
- After 5 failed attempts, apply a 15-minute cooldown.
- Return the same generic 401 response for unknown username, wrong password, inactive account, and throttled account.
- Apply a per-IP and per-account dimension; avoid account-only permanent lockouts that allow denial of service.
- Clear or age out counters after successful authentication according to the chosen policy.
- Return a generic retry response without disclosing whether the username exists.

## Data protection
- Never persist raw passwords, raw access/refresh tokens, or raw IP addresses.
- Derive account and client keys using HMAC-SHA-256 with a dedicated secret, distinct from JWT signing material.
- Do not trust forwarded headers unless the deployment defines trusted proxy CIDRs and middleware validates the immediate peer.
- Restrict table access to the application database role; define retention and cleanup.

## Atomicity and concurrency
- Implement attempt recording and cooldown evaluation in one PostgreSQL transaction using a unique key and atomic upsert.
- Ensure concurrent requests cannot bypass the threshold due to read-then-write races.
- Add an index on the lookup key and expiry timestamp.
- Use database time for window calculations to avoid clock skew between application workers.

## Migration integration
Before coding, confirm the current Alembic head and all revision IDs. Add the model to `backend/app/models/__init__.py` and import it in `backend/migrations/env.py`. The exact `down_revision` must be the actual current head, not a guessed value.
The available GitHub file-content reader did not expose the migrations directory listing in this work session, so no migration has been created and no schema change has been applied.

## Acceptance tests
1. The first four failed attempts remain under threshold; the fifth activates the configured cooldown.
2. Concurrent failures from separate simulated workers cannot exceed the threshold without cooldown being applied.
3. Requests during cooldown receive the generic authentication failure response.
4. Expired windows are eligible for fresh attempts.
5. Successful login follows the documented reset/decay policy.
6. Unknown and existing usernames produce equivalent public response shape.
7. Spoofed forwarded headers are ignored when the peer is not trusted.
8. HMAC secrets are required in production and are not equal to the JWT secret.
9. Migration upgrade and downgrade succeed against a disposable PostgreSQL database.

## Status
- Design and security requirements documented.
- Implementation: not yet committed.
- Alembic migration: not created; current head must be confirmed first.
- Automated tests: not run.
- Production database: not accessed or changed.
- Deployment: not performed.

## Next action
Obtain an authoritative migration revision listing (or repository tree access), confirm the current Alembic head, then implement the atomic PostgreSQL-backed limiter and its tests.
