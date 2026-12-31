# Phase 58 — Notification delivery reliability audit

## Scope
Reviewed the notification model, provider delivery service, background worker, and existing delivery tests. Added focused worker-state tests.

## Findings
- In-app notification idempotency is backed by the unique `event_key` constraint and PostgreSQL conflict handling in the enqueue service.
- Provider delivery worker uses a lease and claim token; completion checks the token before mutating the notification.
- Retry delay is exponential: 30 seconds, 60 seconds, 120 seconds, and so on, capped at one hour. The fifth failure moves the item to `dead_letter`.
- Email and Telegram delivery are gated by active recipient, opt-in preference, and verified destination.
- Provider I/O occurs outside the initial database session in the background worker.

## Tests added
- Stale notification claim token is rejected.
- Current claim token can mark a notification delivered.
- Transient failure schedules retry and clears lease fields.
- Fifth failure moves notification to dead-letter.

## Reliability limitation
A process can crash after a provider accepts a message but before the database records `delivered`. The worker may then retry after lease expiry, so duplicate external delivery remains possible unless the provider supports idempotency or a durable delivery receipt/reconciliation protocol. The current claim token protects database state, not external provider side effects.

## Verification
Phase 57 Application CI and WEBNEXA CI passed on commit `0bec8d43de447addbc868270c6758caa363214b3`. Phase 58 test commit and report are committed; final CI status is pending.
