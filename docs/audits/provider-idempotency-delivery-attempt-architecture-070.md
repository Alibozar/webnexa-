# Phase 70 — Provider Idempotency and Delivery Attempt Architecture Audit

## Scope
Review the current SMTP and Telegram adapters after the Phase 69 failure-injection test. Define safe next steps without claiming provider-level exactly-once delivery.

## Findings
- `SMTPEmailProvider.send` submits an email using SMTP and returns `accepted_by_smtp`. The current adapter does not accept or persist an idempotency key.
- `TelegramBotProvider.send` calls the Bot API `sendMessage` method and returns `accepted_by_telegram`. The current adapter does not pass a delivery idempotency key.
- `Notification.event_key` prevents duplicate creation of the same in-app notification event, but it does not make the external SMTP/Telegram side effect idempotent.
- Worker claim tokens fence database completion by the current lease owner. They cannot undo a provider acceptance that happened before a database failure.
- There is no dedicated durable delivery-attempt model/table in the inspected code.

## Recommended architecture
1. Add a durable `notification_delivery_attempts` table with notification_id, attempt_number, channel, provider, attempt_started_at, provider_accepted_at, completed_at, outcome, sanitized_error_code, and correlation_id.
2. Add a uniqueness constraint for (notification_id, attempt_number) and transactionally create an attempt record before provider I/O.
3. Record provider acceptance separately from final notification state; do not treat an unknown outcome as a definite failure.
4. For SMTP, use a stable Message-ID for correlation where practical, but do not claim that Message-ID prevents recipient-side duplicates.
5. For Telegram, retain returned message identifiers when available for reconciliation; the Bot API sendMessage operation is not made idempotent by an application-generated key.
6. Add an explicit ambiguous outcome state and an operational reconciliation workflow before automatic resend in cases where provider acceptance may have occurred.
7. Add provider-specific idempotency only if the provider documents and supports it. Never invent a header or parameter.

## CI correction
The Phase 68 PostgreSQL fixture was found to violate the existing users table's NOT NULL constraint on `is_active`. The fixture now inserts `is_active=TRUE` and `is_superuser=FALSE` along with the required identity fields. CI must be rechecked on the latest commit before considering this correction verified.

## Limitations
- This phase is an evidence-based architecture audit; it does not add a database migration or delivery-attempt persistence.
- No live SMTP or Telegram requests were sent.
- Exactly-once external delivery is not guaranteed.
- No production deployment, VPS operation, secret update, PR merge or production migration was performed.

## Next phase
Implement the durable delivery-attempt schema and transaction boundaries in a backward-compatible migration, with PostgreSQL integration tests and a rollback plan. Production migration remains separately gated.
