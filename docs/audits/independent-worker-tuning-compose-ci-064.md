# Phase 64 — Independent Worker Tuning and Compose CI

## Scope
Expose independent poll and batch settings for project-event and verification-email workers, and validate the Compose model in GitHub Actions without starting containers.

## Changes
- Added validated settings:
  - `PROJECT_EVENT_WORKER_POLL_SECONDS` (default 3, range >0 to 300)
  - `PROJECT_EVENT_WORKER_BATCH_SIZE` (default 25, range 1 to 500)
  - `VERIFICATION_EMAIL_WORKER_POLL_SECONDS` (default 3, range >0 to 300)
  - `VERIFICATION_EMAIL_WORKER_BATCH_SIZE` (default 20, range 1 to 500)
- Updated worker entrypoints to pass their own batch and polling values to the shared runtime.
- Exposed the settings in the corresponding Compose services.
- Added unit tests for independent values and invalid bounds.
- Added a CI job that creates temporary placeholder secret files and runs `docker compose config --quiet`. The job validates interpolation and Compose structure only; it does not build or start services.

## Verification
The CI result for the final commit is pending at the time this report was authored. The final status must be checked in GitHub Actions before marking this phase fully verified.

## Limitations
- Notification delivery continues to use the existing `NOTIFICATION_WORKER_POLL_SECONDS` and `NOTIFICATION_WORKER_BATCH_SIZE` settings.
- All workers still use the same backend image and shared database/session infrastructure.
- Compose configuration validation does not prove container startup, database connectivity, provider delivery, or production readiness.
- No VPS access, production deployment, migration, secret change, PR merge or DNS change was performed.

## Follow-up
1. Verify final CI results and inspect any failing job logs.
2. Run isolated Compose startup and failure-injection tests in a disposable environment.
3. Measure workload latency and tune each worker's polling/batch defaults.
4. Add independent metrics and alerting before production scaling.
