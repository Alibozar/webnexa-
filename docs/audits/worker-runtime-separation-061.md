# Phase 61 — Worker Runtime Separation

## Scope
Split the existing combined background-worker workload into independently invokable Python process entrypoints. Preserve the existing batch processors, database models, session factory, provider adapters, retry/lease behavior, and configuration.

## Changes
- Added `worker_runtime.py` with a shared lifecycle loop, batch logging, exception isolation, and cancellation propagation.
- Added `notification_delivery_worker.py` for email/Telegram notification delivery.
- Added `project_event_worker.py` for project-event outbox dispatch.
- Added `verification_email_worker.py` for verification-email outbox delivery.
- Added a cancellation-propagation test for the shared runtime.
- Kept the existing `notification_worker.py` combined entrypoint intact for backward compatibility; existing deployments therefore do not change behavior.

## How to invoke
From the backend working directory, each workload can now be launched independently:
- `python -m app.services.notification_delivery_worker`
- `python -m app.services.project_event_worker`
- `python -m app.services.verification_email_worker`

## Important boundaries
This is process-entrypoint separation, not independent microservice extraction. All three workers still use the shared backend database/session infrastructure and existing domain tables. Provider adapters and settings remain shared. No Docker Compose/service topology, deployment manifests, production environment, schema, or migration was changed. The existing combined worker remains available and should not be run alongside the new entrypoints for the same workloads, because that would create competing consumers (leases reduce concurrent claims but do not make duplicate worker fleets operationally desirable).

## Verification
A focused automated test was added. GitHub Actions is the authoritative verification for the final phase commit. Earlier per-file push runs were cancelled by the workflow concurrency policy as subsequent phase files were committed; the final report commit triggers a consolidated run. No local test execution is claimed in this report.

## Follow-up
1. Add dedicated per-worker settings for poll interval and batch size if operationally required.
2. Add worker-specific container commands and non-production deployment configuration.
3. Separate notification-owned persistence and remove cross-domain ORM writes before claiming service-level ownership.
4. Define operational controls for concurrency, health/readiness, shutdown, retries, and dead-letter replay.
