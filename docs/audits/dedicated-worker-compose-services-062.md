# Phase 62 — Dedicated Worker Container Commands

## Scope
Define separate Docker Compose services for the three worker entrypoints added in Phase 61. This is deployment configuration only; no containers were started and no production host was contacted.

## Changes
- Replaced the former combined `worker` service with:
  - `notification-delivery-worker`
  - `project-event-worker`
  - `verification-email-worker`
- All worker services build from the existing `backend/Dockerfile` and run as the existing non-root image user.
- Each service waits for PostgreSQL health and the API container start, preserving the previous dependency pattern around API startup/migrations.
- Secrets are scoped by workload:
  - Notification delivery: database password, SMTP password, Telegram bot token.
  - Project event dispatch: database password only.
  - Verification email: database password, SMTP password, verification-token encryption key.
- Each service runs only its matching Python module entrypoint.

## Operational cautions
- Do not run the legacy combined `python -m app.services.notification_worker` at the same time as these three services. It consumes the same queues and could compete with the split workers.
- This is process/container separation, not independent microservices: all workers still use the same backend image, settings model, database, and ORM ownership.
- The existing `service_started` API dependency does not prove that Alembic migrations have completed. It preserves the previous Compose behavior but is not a strong migration-readiness guarantee.
- Worker-specific healthchecks, dedicated batch-size controls for project-event and verification workers, and per-worker poll intervals are not introduced.
- The Compose topology has been edited in Git only. No `docker compose up`, build, restart, server deploy, or production validation was run.

## Verification
The final commit's GitHub Actions workflow status is recorded after completion. This phase does not claim a live Compose startup or production runtime test.

## Next work
1. Validate Compose rendering and service startup in an isolated non-production environment.
2. Add worker-specific health/readiness and graceful-stop behavior.
3. Add independent poll/batch settings where required.
4. Improve migration readiness dependency rather than relying on `service_started`.
5. Continue data ownership and event-boundary extraction before treating workers as standalone services.
