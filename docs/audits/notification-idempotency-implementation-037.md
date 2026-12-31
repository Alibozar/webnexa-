# WEBNEXA — Phase 37: In-App Notification Idempotency

## Implemented
- Added optional `event_key` to the notification creation schema (1–180 non-whitespace characters).
- Updated `enqueue_in_app_notification()` to use PostgreSQL `INSERT ... ON CONFLICT DO NOTHING` when an event key is supplied.
- Repeated calls with the same key return the existing notification rather than inserting another row.
- Rejects reuse of the same global event key by a different recipient.
- Updated the privileged in-app notification API route to use the idempotent enqueue service and return HTTP 409 for a cross-recipient key collision.
- Added schema tests for valid, empty, whitespace-only, and overlong event keys.

## Transaction contract
The enqueue helper flushes/inserts within the caller's transaction and does not commit. Business producers must call it in the same transaction as the business state change and supply a stable deterministic event key. Omitting the key retains legacy non-idempotent behavior. The global unique key must therefore be namespaced by business event and recipient where appropriate.

## Not included
- Existing producers outside the inspected API route are not automatically migrated to stable event keys.
- PostgreSQL concurrent-producer integration tests have not yet been added.
- External email/Telegram exactly-once delivery is not solved by this in-app idempotency change.
- Email verification outbox and Telegram update-id replay protection remain open.

## Acceptance
PARTIAL — code and schema regression tests committed; GitHub Actions validation is pending. Do not claim full concurrency safety until PostgreSQL integration tests pass. No production database or deployment was touched.
