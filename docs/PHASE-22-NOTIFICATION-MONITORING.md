# Phase 22 — Notification Monitoring & Dead-Letter Management

## Delivered
- Added owner/admin-restricted operational endpoints using the existing `USERS_WRITE` permission.
- `GET /api/v1/notifications/ops/summary` reports email/Telegram counts grouped by delivery status.
- `GET /api/v1/notifications/ops/dead-letter` returns a bounded, paginated dead-letter queue.
- `POST /api/v1/notifications/ops/dead-letter/{notification_id}/requeue` atomically moves a dead-letter item back to queued state and resets its retry counter.

## Privacy and access controls
- The endpoints require `USERS_WRITE`; current role mapping grants that permission to owner/admin and superusers bypass the role map through the shared dependency.
- Operational listings do not return message title/body, recipient ID, email address, Telegram chat ID, or raw provider error text. They expose only whether an error exists.
- Requeue uses a conditional database update on the dead-letter status, preventing two concurrent operators from requeueing the same item successfully.

## Operational behavior and limitations
- Requeue resets attempts to zero and clears the previous error and delivery timestamp. It does not itself send a message; the background worker must be running.
- Requeue is an operator action and may cause a message to be delivered again. Confirm the underlying issue before requeueing to reduce duplicate-delivery risk.
- Delivery remains at-least-once. Provider acceptance followed by a database commit failure can still result in a duplicate.
- The endpoints are API foundations; no admin dashboard UI, alerting, operator audit table, rate limiting, or live database verification is included in this phase.
- Existing worker still requires PostgreSQL for `SKIP LOCKED`; no production worker or provider account was started or connected.

## Verification
- Reviewed current notification model, dispatcher, worker, permission mapping, API router and migration 0015 before changes.
- GitHub source commit created. Runtime API tests, PostgreSQL migration tests and concurrency tests were not executed in this environment.
