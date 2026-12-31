# Phase 15 — Notification & Communication System

## Delivered
- Added per-user in-app notification records with queued/delivered state fields, read state, attempt count and last error.
- Added authenticated notification inbox (latest 100), recipient-scoped mark-as-read, and staff-authorized notification creation.
- Added a reusable service helper to enqueue an in-app notification within the caller's database transaction.
- Added migration `0010_notifications` after `0009_document_management`.
- External channels are intentionally rejected by the API until providers, secrets, consent, retry worker and delivery monitoring are configured.

## API
- `GET /api/v1/notifications/me` — current user's notification inbox.
- `PATCH /api/v1/notifications/{notification_id}/read` — mark own notification as read.
- `POST /api/v1/notifications` — authorized staff queues an in-app notification for an active user.

## Not yet connected
- Telegram bot and email providers; no bot token, SMTP/API credential or external account was accessed.
- Automatic event hooks from CRM, projects, finance, contracts or delivery.
- Background delivery worker, retry/backoff, dead-letter processing, templates, preferences, unsubscribe/consent, localization and delivery receipts.
- Browser push/mobile push and real-time WebSocket updates.

## Verification boundary
Schema tests were added but not executed. PostgreSQL migration and API runtime were not executed. No production data, external messaging provider, DNS or deployment was touched.
