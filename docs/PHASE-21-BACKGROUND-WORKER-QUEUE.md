# Phase 21 — Background Worker & Notification Queue

## Implemented
- Database-backed polling worker for email and Telegram notifications.
- PostgreSQL row selection uses FOR UPDATE SKIP LOCKED to let multiple workers claim disjoint rows.
- Worker processes bounded batches and logs batch outcomes without logging message content or recipient data.
- Configurable polling interval and batch size.
- Retry scheduling column supports exponential backoff, wired into the delivery dispatcher.
- In-app notifications are not sent externally and are excluded from this worker.

## Run locally
From the backend directory after installing dependencies, applying migrations and configuring .env:
python -m app.services.notification_worker

Run more than one worker only on PostgreSQL; SKIP LOCKED is the concurrency mechanism. Do not use SQLite to validate multi-worker behavior.

## Delivery semantics and limits
- Delivery is at-least-once, not exactly-once: if a provider accepts a message but the database commit fails, a retry can send a duplicate. Provider-side idempotency is not available for ordinary SMTP/Telegram sendMessage.
- No Redis/Celery dependency is introduced; PostgreSQL is the durable queue.
- This is a worker process, not a managed service. Process supervision, deployment manifests, alerts, dead-letter requeue tooling and rate limiting remain operational work.
- Worker does not register Telegram webhook or configure provider credentials.

## Verification status
Unit tests for batch-size guards are added but not executed. PostgreSQL migrations, concurrent worker tests, provider integration and runtime supervision have not been executed. No production worker was started.
