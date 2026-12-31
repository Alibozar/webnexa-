# Phase 60 — Notification microservice extraction readiness

## Executive result
The current notification capability is a modular worker inside the backend repository, not an independently deployable microservice. Extraction should be staged; a direct split would currently carry shared persistence and runtime coupling into the new service.

## Evidence from current implementation
- API application imports and mounts notification routers in `backend/app/main.py`.
- The notification worker imports the shared `SessionLocal`, notification/user/preference ORM models, provider implementations, verification-email outbox processor, and project-event dispatcher.
- One `run_worker()` loop processes three workloads: channel notifications, project-event outbox, and verification-email outbox.
- Project-event dispatcher directly inserts into the notification table through `enqueue_in_app_notification`.
- Verification-email outbox has its own claim/finish flow but uses the same backend database/session infrastructure.
- Backend Dockerfile currently builds the API image; no independently defined notification-worker image or service boundary is evidenced by this audit.

## Readiness assessment

| Area | Current state | Extraction implication |
|---|---|---|
| Runtime boundary | Shared worker loop | Split workload entrypoints first |
| Database boundary | Shared database and ORM models | Define ownership and data-access contract |
| Event contract | Project event envelope v1 exists | Preserve/version contract for producer-consumer |
| Notification idempotency | Unique event key and conflict-safe insert | Keep as consumer-owned invariant |
| Provider integration | SMTP and Telegram in worker | Move behind notification-owned adapters |
| Verification emails | Separate outbox, same worker/database | Decide whether this belongs to notification service |
| Health/monitoring | API liveness route; worker logs | Add worker readiness and metrics separately |
| Deployment | Shared backend build/runtime | Create dedicated worker image and deployment config |

## Required target boundaries
1. Notification service owns notification records, delivery attempts, preferences, provider adapters, and notification delivery lifecycle.
2. Project service publishes versioned events and does not write directly to notification-owned tables after extraction.
3. Verification email delivery ownership must be explicitly decided; do not silently mix identity verification workflows with general notifications.
4. Producers communicate through a versioned event contract and durable delivery mechanism. Consumers must be idempotent.
5. API and worker deployments have separate health/readiness checks, resource limits, secrets, scaling policies, and release procedures.

## Recommended extraction sequence
- Stage A: split the current worker into independent entrypoints for channel notifications, project events, and verification email processing while retaining the existing deployment and database.
- Stage B: define notification-owned repository/service interfaces and remove direct cross-domain ORM writes from project-domain code.
- Stage C: establish a stable event contract, consumer idempotency, replay/dead-letter operations, and integration tests.
- Stage D: create a dedicated notification worker container and isolated configuration; deploy in a non-production environment first.
- Stage E: migrate notification persistence ownership only after compatibility, backfill, rollback, and operational runbooks are proven.

## Blocking risks
- Direct project-event dispatcher access to Notification ORM means service ownership is not yet enforced.
- Shared DB/session infrastructure means the worker is not independently data-isolated.
- The single worker loop couples availability and scaling of three workloads.
- External provider delivery still has an at-least-once failure window if the provider accepts a message before the DB completion commit.

## Phase decision
**Not ready for independent production extraction.** The code has useful modular components and a versioned project event contract, but runtime, persistence, and domain ownership boundaries remain shared. Proceed with Stage A only; no production deployment, schema migration, event transport replacement, or PR merge is authorized by this phase.
