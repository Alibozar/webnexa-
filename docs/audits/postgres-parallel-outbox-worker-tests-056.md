# Phase 56 — PostgreSQL parallel outbox worker tests

## Scope
Added PostgreSQL-backed integration tests for the project event outbox claim operation.

## Coverage added
- Two concurrent workers claim two pending rows without claiming the same row.
- A row with an active lease is not immediately claimable by a second worker.
- The tests use the configured `TEST_DATABASE_URL` and the actual dispatcher claim implementation, with the dispatcher session factory redirected to the isolated test engine.

## Verification
The tests are committed and CI is running. They are not marked passed until the PostgreSQL CI job completes successfully.

## Boundaries
These tests exercise claim/lease behavior, not full notification delivery, crash recovery across process restarts, or external exactly-once delivery. They do not change production data or enable the outbox feature flag.
