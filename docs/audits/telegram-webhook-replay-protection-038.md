# Phase 38 — Telegram webhook replay protection and notification outbox assessment

## Scope
- Add durable Telegram Bot API update_id deduplication.
- Ensure ignored but authenticated webhook updates are committed to the deduplication ledger.
- Add PostgreSQL integration coverage for sequential replay and concurrent duplicate delivery.
- Assess email verification delivery reliability.

## Implemented
- Added telegram_webhook_updates with update_id as a primary key.
- Webhook claims update_id using PostgreSQL INSERT ... ON CONFLICT DO NOTHING RETURNING.
- Replayed updates return an idempotent OK response without processing the message again.
- Authenticated updates that are irrelevant, malformed for the verification flow, or contain no matching challenge are committed so that retries do not repeatedly enter the handler.
- Added migration 0017_telegram_webhook_dedup.

## Important transaction behavior
The update_id claim and the Telegram verification state change share the same database transaction. A successful verification commits both together. If processing raises before commit, the transaction rolls back and Telegram may retry; this is intentional so a failed processing attempt is not permanently marked complete.

## Email verification outbox — not implemented
The current email verification flow sends SMTP before committing the challenge. A transactional outbox would remove this dual-write gap, but the existing notification delivery worker deliberately skips email to unverified addresses. Reusing it for verification would be incorrect. A safe implementation needs a dedicated verification-email outbox and a protected token payload (encryption/key management, retention, and redaction policy). Storing the raw verification token in a general notification row is not acceptable. This item remains open and is not represented as complete.

## Validation
- PostgreSQL integration tests added; they require TEST_DATABASE_URL and are skipped when it is absent.
- CI status must be checked after this commit; a skipped integration test is not evidence of a successful live PostgreSQL concurrency test.
- No production migration or deployment was run.

## Acceptance
PARTIAL — Telegram replay protection implemented in code; PostgreSQL tests are conditional on TEST_DATABASE_URL; email verification outbox remains open pending a secure token-payload design.
