# Phase 41 — Notification worker lease hardening

## Implemented
- Added nullable `claim_token` and `claimed_until` columns to `notifications`.
- Added Alembic migration `0020_notification_worker_leases`, chained after migration 0019.
- Worker claims one due email/Telegram notification using `FOR UPDATE SKIP LOCKED`, persists a random token and 120-second lease, and commits before provider I/O.
- Recipient activation, consent, and verified-destination checks remain enforced before delivery.
- Delivery completion/retry/skipped updates require the same claim token, preventing a stale worker from overwriting a newer claim's database state.
- Provider exceptions are logged by exception class only; retry schedule remains exponential and capped at five attempts.

## Important limitations
- Delivery is still at-least-once. If the provider accepts a message and the worker crashes before completion is committed, a later lease reclaim may send it again.
- The lease is fixed at 120 seconds and is not renewed. Provider calls must reliably complete within that window; otherwise two workers can overlap on the same external side effect. A provider timeout shorter than the lease or lease heartbeat is required before production.
- A stale worker may still complete its external provider call after losing its lease; the claim-token guard protects database state, not the provider side effect.
- Existing `deliver_notification` remains available to other callers and still holds a row lock during provider I/O. The background worker path no longer calls it.
- No PostgreSQL concurrency, lease-expiry, provider-timeout, or crash-recovery integration test has yet been executed.

## Verification required
1. CI must pass on the latest branch head.
2. Add/run PostgreSQL integration tests for simultaneous claims, expired lease reclaim, stale completion, retries, and dead-letter.
3. Set provider connection/read timeouts below 120 seconds or implement lease renewal.
4. Review and apply migrations 0019 and 0020 only after staging validation and backup.
5. Keep production deployment blocked until these checks pass.

## Status
Code and migration committed to `fix/audit-remediation-2026-12`. No production migration or deployment was performed. Production readiness remains **NO-GO** pending verification.
