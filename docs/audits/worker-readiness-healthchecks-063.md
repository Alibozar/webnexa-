# Phase 63 — Worker Readiness, Healthchecks and Graceful Shutdown

## Scope
Improve the runtime lifecycle of the three dedicated worker containers without changing their business processing functions or production runtime.

## Changes
- Worker startup now checks the shared PostgreSQL connection with `SELECT 1` before declaring readiness.
- Each worker writes a heartbeat marker at startup and after each successful batch cycle.
- Each worker removes its heartbeat marker during normal/cancelled shutdown.
- The shared runtime registers a SIGTERM handler that cancels the worker task, allowing the loop's cleanup path to run.
- Docker Compose now defines a heartbeat-based healthcheck for each worker. A marker older than 180 seconds is considered unhealthy; checks run every 30 seconds with a 30-second start period.
- Runtime tests cover readiness invocation, cancellation propagation and heartbeat cleanup.

## Health semantics and limitations
- The marker indicates that the worker passed its startup DB check and has continued to complete batch cycles; it is not a full synthetic delivery test.
- A worker blocked in a long batch can become unhealthy after 180 seconds even if the operation is still in progress. Tune this threshold if measured batch duration requires it.
- A transient database or batch exception prevents heartbeat refresh, so the container becomes unhealthy if successful cycles do not resume.
- Compose healthchecks report health but do not themselves restart a container. The existing `restart: unless-stopped` policy restarts exited containers, not merely unhealthy ones.
- SIGTERM cleanup is best-effort and depends on the process receiving the signal and completing its async cancellation path.
- The workers still share the backend database, ORM and settings. No independent service ownership is claimed.

## Verification
GitHub Actions results for the final phase commit are recorded after completion. No local Docker Compose startup, live DB test, production deployment or VPS operation is claimed.

## Follow-up
1. Verify the Compose file with the Docker Compose CLI in an isolated environment.
2. Exercise DB outage, slow batch, SIGTERM and restart scenarios.
3. Add measured per-worker health thresholds and separate batch/poll settings.
4. Consider external metrics and alerting; a container healthcheck is not an observability platform.
5. Continue separating notification data ownership and cross-domain event contracts.
