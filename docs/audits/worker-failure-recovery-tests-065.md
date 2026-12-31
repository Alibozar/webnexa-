# Phase 65 — Worker Failure Recovery Tests

## Scope
Add focused runtime tests for database readiness failure and recovery after a transient batch exception. This phase validates worker-loop behavior with controlled test doubles; it does not claim live infrastructure fault-injection.

## Changes
- Added a startup failure test: when the database readiness probe raises, the worker batch is not started and no heartbeat file is left behind.
- Added a transient batch failure test: the worker logs/catches a normal batch exception, waits using its configured poll interval, and attempts the next batch; cancellation on the second attempt propagates and cleanup removes the heartbeat.
- Retained the existing cancellation propagation and cleanup test.

## Verification
GitHub Actions for the final phase commit must complete successfully before this phase is marked CI-verified. See the repository Actions page:
https://github.com/Alibozar/webnexa-/actions

## Limitations
- These tests mock the database readiness check and do not stop or restart a real PostgreSQL service.
- They do not validate provider-side duplicate delivery, expired lease recovery against a live database, Docker restart behavior, or multi-worker concurrency.
- No production deployment, VPS operation, schema migration, secret modification or PR merge was performed.

## Follow-up
1. Run disposable PostgreSQL outage/recovery integration tests.
2. Validate lease expiry and re-claim after forced worker termination.
3. Test SIGTERM during an in-flight provider call and document duplicate-delivery semantics.
4. Validate the Compose stack in an isolated environment.
