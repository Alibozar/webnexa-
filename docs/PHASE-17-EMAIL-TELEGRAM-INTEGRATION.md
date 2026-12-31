# Phase 17 — Email & Telegram Provider Adapters

## Delivered
- Added an SMTP email adapter using Python's standard library.
- Added a Telegram Bot API adapter using an asynchronous HTTP client.
- Added explicit environment configuration for SMTP and Telegram credentials.
- Provider adapters fail closed when credentials are absent.
- Added tests for missing-provider-configuration behavior.

## Safety and operational boundary
- API routes do not automatically send external messages. Adapters are not wired to notification creation or a background worker.
- No email address or Telegram chat ID is collected or stored by these adapters.
- No secrets, real recipients or provider accounts were added to the repository.
- SMTP success means the SMTP server accepted the message, not that the recipient received or read it.
- Telegram success means the Bot API accepted the request, not that the user read it.
- Before enabling outbound messages, add verified recipient destinations, explicit channel consent, preferences, localization templates, rate limits, retry/dead-letter processing and delivery audit records.
- Credentials must be supplied through environment variables or a managed secret store, never committed.

## Verification
Provider configuration guard tests were added but not executed. No live SMTP server, Telegram bot, external account, production database or deployment was accessed.
