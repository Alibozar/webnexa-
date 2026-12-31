# Phase 18 — Notification Center & User Preferences

## Delivered
- Per-user notification preference record with in-app, email and Telegram opt-in flags.
- Supported interface locales: Uzbek (uz), Russian (ru), English (en).
- Self-service endpoints for reading/updating the current user's preferences.
- Notification list pagination, unread count, and mark-all-read endpoint.
- Email/Telegram preferences record user choice only. External delivery remains disabled until destination verification, provider worker, consent audit and delivery safeguards are implemented.

## API
- GET /api/v1/notifications/me?limit=50&offset=0
- GET /api/v1/notifications/unread-count
- PATCH /api/v1/notifications/read-all
- GET /api/v1/notifications/preferences/me
- PATCH /api/v1/notifications/preferences/me
- Existing single-notification read and staff-created in-app notification endpoints remain.

## Privacy and security
- Users can access and change only their own preference record.
- No Telegram chat ID, email destination, provider token or other secret is accepted by these endpoints.
- External channel opt-in is not proof of address ownership or verification and does not cause messages to be sent.
- Existing event_key uniqueness remains unchanged.

## Verification status
Schema-level tests are added but have not been executed. Migration, database integration, API runtime, provider delivery and end-to-end tests have not been run. No production service or external provider was connected.
