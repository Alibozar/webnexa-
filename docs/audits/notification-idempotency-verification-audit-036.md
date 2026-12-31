# WEBNEXA — Phase 36: Notification Idempotency and Verification Flow Audit

## Scope
Read-only review of notification enqueueing and email/Telegram destination verification. No production database, provider account, webhook, or server was accessed.

## Findings

### NTF-36-01 — Event-key uniqueness is not consistently used (Medium)
The `notifications.event_key` column has a nullable unique constraint, but `enqueue_in_app_notification()` does not accept an event key and inserts a new row on every call. The in-app notification API route also creates rows without a stable key. The database constraint only protects callers that actually supply a key. Duplicate workflow notifications therefore remain possible when producers retry.

**Recommendation:** define stable event-key formats per business event, include recipient/channel in the key where appropriate, and use PostgreSQL `INSERT ... ON CONFLICT DO NOTHING RETURNING` (or equivalent) within the business transaction. Add tests for concurrent duplicate producer calls.

### NTF-36-02 — Email verification has an external-send/DB-commit crash window (Medium)
The email request endpoint inserts a challenge and flushes it, sends email through SMTP, and commits only after the send returns. If SMTP accepts the email but the DB commit fails, the user can receive a token whose challenge was not persisted. If the SMTP outcome is ambiguous, the caller cannot safely know whether a resend is needed.

**Recommendation:** persist a verification-delivery outbox record and challenge atomically, then send asynchronously. Keep token material protected; avoid storing raw verification tokens in general-purpose notification content or logs.

### NTF-36-03 — Telegram webhook update replay handling needs explicit coverage (Medium)
The webhook validates a shared secret and consumes an unexpired challenge under a row lock. However, there is no visible durable Telegram update-id deduplication in the inspected endpoint. Challenge consumption limits repeat token use, but webhook replay and concurrent delivery behavior should be tested against PostgreSQL.

**Recommendation:** persist and uniquely constrain Telegram update IDs, and add replay/concurrency integration tests.

### NTF-36-04 — Verification throttling is database-backed but coverage should include concurrency (Low/Medium)
The request limiter uses a transaction advisory lock per user and channel, then counts challenges in a 15-minute window. This is a sound serialization approach for PostgreSQL, but the inspected tests do not demonstrate concurrent requests hitting the cap.

## Evidence reviewed
- `backend/app/services/notifications.py`
- `backend/app/models/notifications.py`
- `backend/migrations/versions/0011_notification_event_keys.py`
- `backend/app/api/routes/notification_verification.py`
- `backend/app/services/notification_verification.py`
- `backend/tests/test_notification_worker_config.py`

## Acceptance status
AUDIT COMPLETE; REMEDIATION NOT IMPLEMENTED. Findings require schema/API design and PostgreSQL integration tests. No production changes or deployments were made. Production remains NO-GO until the remaining reliability, security, configuration, and operational checks pass.
