# Phase 72 — Notification Delivery Attempt Lifecycle Integration

## Scope
Connect the durable delivery-attempt table to the notification worker. Persist an attempt before external provider I/O, record provider acceptance, and preserve an explicit ambiguous outcome when completion cannot be confirmed.

## Implemented
- Added a helper that creates and commits a `started` attempt before SMTP/Telegram send.
- Attempt numbers are allocated as `MAX(attempt_number) + 1` per notification, rather than relying on the notification retry counter. This avoids reuse after a worker crash between provider acceptance and notification completion.
- After the provider returns successfully, the attempt is marked `provider_accepted` with an acceptance timestamp.
- After notification completion, the attempt is marked `delivered` only when the notification completion result is `delivered`; otherwise it is marked `ambiguous`.
- Provider exceptions are conservatively classified as `ambiguous` unless they are known local configuration/validation failures (`ProviderNotConfigured`, `ValueError`). A sanitized exception class name is stored, not raw exception text or secrets.
- Added/updated a worker-state test to assert that provider acceptance followed by notification DB completion failure produces a retry and an ambiguous attempt state.

## Important limitations
- This is durable attempt history, not exactly-once delivery. SMTP and Telegram send operations still do not expose a universal idempotency key; duplicate external messages remain possible after an ambiguous outcome.
- Telegram provider currently returns only a generic accepted status; its Telegram message ID is not yet propagated into the attempt record.
- Attempt lifecycle update failures can themselves leave the attempt in `started` or `provider_accepted`; reconciliation and operator workflow are required before safely resending.
- Existing synchronous `deliver_notification` helper was not changed; lifecycle integration is in the lease-based worker path.
- No provider-specific retry suppression/reconciliation endpoint is implemented in this phase.

## Verification
The Phase 71 CI runs passed for commit `39991beec19616502d469c35038b76da900310fd`. Phase 72 changes require their own CI result. PostgreSQL tests are only authoritative when `TEST_DATABASE_URL` is configured and the tests execute rather than skip.

## Safety boundary
No production migration, deployment, live SMTP/Telegram send, PR merge, or server operation was performed.

## Next
Phase 73 should implement reconciliation for stale `started` / `provider_accepted` attempts, expose safe operational queries, and prevent automatic resend while the provider outcome remains ambiguous.
