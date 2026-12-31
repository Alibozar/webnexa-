# Phase 19 — Notification Delivery Engine

## Implemented
- Fail-closed delivery dispatcher for queued email and Telegram notification records.
- Email delivery requires explicit user opt-in and an email_verified_at timestamp.
- Telegram delivery requires explicit opt-in, telegram_chat_id and telegram_verified_at.
- Provider failures increment attempts, retain a bounded error message, retry up to five attempts, then move to dead_letter.
- Delivered records receive delivered_at and duplicate attempts on delivered records are ignored.
- Added migration for verified destination metadata.

## Important operational boundary
This phase adds a dispatch service, not a continuously running worker or provider webhook verification flow. No user destination is populated by this change. Existing SMTP/Telegram provider adapters are only invoked if a trusted verification process has populated the corresponding verification fields and the user opted in. Do not manually mark arbitrary destinations verified.

## API and operations
No public endpoint is added to set verification fields. Verification must be implemented through signed email links and a Telegram bot deep-link/webhook handshake before outbound delivery can be enabled safely.

## Verification status
A fail-closed test is added but not executed. Migration, DB concurrency, provider calls, retry scheduling, worker process supervision and end-to-end delivery are not run. No provider credentials were added and no external message was sent.
