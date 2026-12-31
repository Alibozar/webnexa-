# WEBNEXA API foundation

FastAPI backend scaffold for the WEBNEXA public site, CRM, finance and client portal.

## Local setup
1. Use Python 3.11+.
2. Create a virtual environment and install `pip install -r requirements-dev.txt`.
3. Copy `.env.example` to `.env`, set a local PostgreSQL URL and generate JWT_SECRET_KEY with `openssl rand -hex 32`.
4. Apply migrations: `alembic upgrade head` from the `backend` directory.
5. Start: `uvicorn app.main:app --reload` from the `backend` directory.

## Authentication and security
- Passwords use Argon2; JWT access tokens use HS256 and expire after 30 minutes by default.
- Refresh-token rotation, password reset, MFA, login rate limiting, account lockout, session revocation and persistent general audit events are not implemented.
- Public lead intake has no rate limiter, CAPTCHA, bot detection, request-size limit or abuse monitoring. Do not expose publicly until added.
- No production database has been created or migrated. Never commit a real .env or credentials.
- Tests, migrations, database connection and API runtime checks have not been executed in this implementation environment.

## Roles
- owner/admin: all defined permissions.
- manager: leads, projects, read-only finance.
- sales: leads and project read.
- developer: project access.
- accountant: finance and project read.
- client: isolated customer portal read/write permissions only.

## CRM, project and finance
- CRM: `/api/v1/crm` — leads, clients, activities and dashboard.
- Projects: `/api/v1/projects` — projects and tasks.
- Finance: `/api/v1/finance` — quotes, invoices, manual payments and dashboard.
- Finance is operational billing only; no payment provider or statutory accounting ledger is connected.

## Contracts and delivery
- `POST/GET /api/v1/delivery/contracts`
- `PATCH /api/v1/delivery/contracts/{contract_id}/status`
- `POST/GET /api/v1/delivery/projects/{project_id}/orders`
- `PATCH /api/v1/delivery/orders/{order_id}/status`
- Contract acceptance is a manual internal record, not a cryptographic e-signature.

## Client portal (Phase 13)
- `POST /api/v1/portal/users` — owner/admin creates a portal login linked to a client record.
- `GET /api/v1/portal/me/projects` — list only projects belonging to the authenticated client.
- `GET /api/v1/portal/projects/{project_id}/orders`
- `GET /api/v1/portal/projects/{project_id}/contracts` — sent/accepted contracts only.
- `GET/POST /api/v1/portal/projects/{project_id}/comments`
- Client project access is filtered by both project ID and authenticated user's client ID.

## Secure document metadata (Phase 14)
- Staff document metadata and immutable version-intent endpoints are available under `/api/v1/documents`.
- Client document listing is scoped to own projects and exposes only versions marked `available`.
- No file bytes, object storage, malware scanning or signed download URLs are enabled. Version intents remain `awaiting_storage`.

## Notifications (Phase 15)
- `GET /api/v1/notifications/me` — current user's latest 100 notifications.
- `PATCH /api/v1/notifications/{notification_id}/read` — mark own notification as read.
- `POST /api/v1/notifications` — staff with user-write permission queues an in-app notification for an active user.
- A service helper can enqueue in-app notifications within the caller's transaction.
- Telegram and email providers are not configured; external channel requests are rejected. No provider credentials were added.
- Automatic domain event hooks, background delivery/retry workers, templates, localization, user preferences and external delivery receipts remain future work.

## Event-driven workflow (Phase 16)
- Project status changes notify the project owner and active client-portal users linked to that client.
- Task creation and reassignment notify the assigned staff member.
- Contract and work-order creation/status changes notify the project owner and active client-portal users.
- Workflow notifications are inserted in the same database transaction as the state change.
- Per-recipient event keys have a unique database constraint (migration `0011_notification_event_keys`) to prevent duplicate records for repeated event keys.
- These are in-app notifications only. Email/Telegram, scheduled invoice reminders, quote-expiry jobs and background delivery workers are not active.

## Email and Telegram provider adapters (Phase 17)
- Optional SMTP and Telegram Bot API adapters are available in `app.services.message_providers`.
- Configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_STARTTLS`, `EMAIL_FROM`, or `TELEGRAM_BOT_TOKEN` through the runtime environment.
- Empty provider credentials cause a safe `ProviderNotConfigured` error.
- Adapters are not automatically invoked by API routes or a background worker. No outbound messages are sent merely by creating an in-app notification.
- Verified destinations, consent/preferences, localized templates, rate limiting, retries/dead-letter handling and delivery audit remain required before production activation.


## Current implementation status (2026-12-31)

- Email/Telegram provider adapters, verified-destination challenges, opt-in preferences, retry scheduling and a separate PostgreSQL SKIP LOCKED notification worker are implemented in source. Owner/admin operations endpoints expose safe delivery counts, a paginated dead-letter queue and conditional requeue.
- Domain workflow hooks currently enqueue in-app notifications. Automatic email/Telegram enqueue from CRM, finance, contract and project events is not yet integrated; do not assume external messages are sent.
- Requeue resets the retry counter and can cause duplicate delivery. Delivery semantics remain at-least-once; confirm the original failure before requeueing.
- The separate phase21–phase34 accounting/outbox experiments are not integrated into the main FastAPI app or the main Alembic migration chain. They are prototypes, not a supported production ledger.
- The public contact form remains disabled and is not connected to the public lead endpoint.
- Root CI now runs backend tests and frontend lint/build on relevant changes. A successful GitHub Actions run is still required before treating those checks as passed.


## Public contact form integration

- The Next.js contact page now renders Uzbek/Russian/English form copy and posts to the same-origin `POST /api/leads` route.
- The Next.js route validates the request shape and body size, then forwards to the FastAPI public `POST /api/v1/leads` endpoint. Configure `WEBNEXA_API_URL` in the Next.js server environment to the private/reachable FastAPI base URL (for example `http://127.0.0.1:8000/api/v1` when both services share a host/network). Do not expose database credentials or provider secrets to browser variables.
- FastAPI persists the lead only when explicit consent is true. The public endpoint still needs distributed rate limiting, bot/abuse protection, operational monitoring and privacy-retention policy before public production exposure.
- This change was committed to source; a successful frontend build, backend test run and live end-to-end submission are not yet evidenced.


## Login throttling

The login endpoint uses a PostgreSQL-backed attempt counter shared by backend workers. Configure `LOGIN_THROTTLE_HMAC_SECRET` with a dedicated random secret of at least 32 characters; do not reuse `JWT_SECRET_KEY` and do not commit either value. The current policy uses five failed attempts in a 15-minute window and a 15-minute cooldown, applied to HMAC-derived account and client-address keys. The immediate peer address (`request.client.host`) is used; forwarded headers are deliberately not trusted by the application. If running behind a reverse proxy, configure trusted proxy handling at the ASGI/server edge before relying on client-IP limits.

Apply database migrations using the normal deployment migration process before enabling this code. Migration `0016_login_attempt_throttling` follows `0015_notification_retry_schedule`. No production migration was run as part of this change. Counters are cleared for both keys after successful login; operators should add a scheduled retention cleanup for stale rows before production rollout.
