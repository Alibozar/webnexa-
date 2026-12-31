# Phase 20 — Email & Telegram Verification

## Implemented
- Cryptographically random one-time challenge tokens; only HMAC digests are stored.
- Expiring challenges with one-time consumption.
- Authenticated email verification request and confirmation.
- Email delivery uses configured SMTP adapter and rolls back challenge if delivery fails.
- Authenticated Telegram challenge generation returns a bot deep link.
- Telegram webhook validates Telegram's configured secret header, accepts /start challenge payloads, and binds the sender chat ID to the authenticated account.
- User destination verification timestamps are set only after successful challenge completion.

## Configuration
- NOTIFICATION_VERIFICATION_MINUTES (default 15)
- TELEGRAM_BOT_USERNAME (without @)
- TELEGRAM_WEBHOOK_SECRET (random secret configured in Telegram webhook setup)
- Existing SMTP and TELEGRAM_BOT_TOKEN settings remain required for delivery.

## API
- POST /api/v1/notification-verification/email/request
- POST /api/v1/notification-verification/email/confirm — JSON body: { "token": "..." }
- POST /api/v1/notification-verification/telegram/request
- POST /api/v1/notification-verification/telegram/webhook — Telegram webhook only; requires X-Telegram-Bot-Api-Secret-Token.

## Security boundaries
- Tokens are never persisted in plaintext and expire after the configured interval.
- Confirmation is single-use and scoped to the current user for email.
- Telegram binding requires a webhook secret and a valid, unexpired, unused challenge.
- No endpoint permits a user to directly set verification timestamps or Telegram chat IDs.
- Do not configure the webhook publicly until HTTPS, secret, rate limits and operational monitoring are ready.

## Not included
- Telegram webhook registration/production activation.
- Email verification rate-limit storage and abuse monitoring.
- Background worker/scheduler and delivery queue supervision.
- End-to-end tests against real SMTP or Telegram.
