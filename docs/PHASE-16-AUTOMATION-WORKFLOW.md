# Phase 16 — Automation & Event-Driven Workflow

## Delivered
- Added a shared workflow event helper that creates in-app notification records in the same database transaction as the business change.
- Added deterministic per-recipient event keys and a database uniqueness constraint to prevent duplicate event records on retried event processing.
- Project status changes notify the project owner and linked client portal users.
- Task creation/assignment changes notify the assigned staff member.
- Work-order status changes notify the project owner and linked client portal users.
- Contract status changes notify linked client portal users.
- Events contain short operational summaries, not contract body, payment credentials or other sensitive payloads.

## Transaction behavior
Notifications are inserted before the business transaction commits. A failure to persist the notification fails the same transaction, preventing silent divergence. The event key provides database-level deduplication for a retried event key. This is not a standalone distributed message broker or delivery worker.

## API behavior
Existing project, task, contract and work-order APIs now create in-app notifications on the listed state changes. Existing notification inbox APIs remain unchanged.

## Not implemented
- Email/Telegram delivery, provider credentials or external accounts.
- Background worker, exponential retry, dead-letter queue, provider webhooks or delivery receipts.
- Scheduled invoice reminders and automatic quote-expiry scheduler.
- Configurable user preferences, quiet hours, templates, language rendering and unsubscribe/consent flows.
- Full domain-event outbox/broker integration. Existing legacy finance outbox modules have not been wired into this new API.

## Verification
Schema and helper tests were added but not executed. PostgreSQL migration, concurrency/idempotency integration tests and API runtime were not executed. No production service, database, DNS or deployment was accessed.
