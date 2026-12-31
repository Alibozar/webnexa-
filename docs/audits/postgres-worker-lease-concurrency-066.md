# Phase 66 — PostgreSQL Worker Lease Recovery and Concurrency

## Scope
Strengthen the PostgreSQL integration coverage for project-event outbox claims, focusing on concurrent workers attempting to claim the same pending event.

## Existing integration coverage reviewed
The existing `backend/tests/test_project_event_dispatcher_postgres.py` already exercises:
- Two workers claiming two different pending rows concurrently.
- An active lease preventing a second claim.
- An expired lease being reclaimed with a new claim token.
- A stale claim token being rejected after the row is reclaimed, while the fresh token can complete it.

## New test
- Added `test_parallel_workers_cannot_claim_the_same_outbox_row`.
- It creates one pending row, starts two claim attempts concurrently, and asserts exactly one receives the row and a claim token.
- This checks the PostgreSQL locking behavior used by `FOR UPDATE SKIP LOCKED` under the configured CI test database.

## Verification
The PostgreSQL integration test is conditional on `TEST_DATABASE_URL`; without that environment variable it is skipped. GitHub Actions status for the final commit must be checked before marking this phase CI-verified.

## Limitations
- The test simulates concurrent claim attempts; it does not kill an actual worker process.
- Lease recovery is tested by setting the lease expiry in the database, not by waiting for a real 120-second lease.
- It does not prove exactly-once delivery to email or Telegram providers. A provider may accept a message before a process crash and the database completion update, so a retry can still duplicate an external side effect.
- No live provider, VPS, production database, deployment, schema migration or PR merge was used.

## Follow-up
1. Add PostgreSQL-backed claim/recovery coverage for notification and verification-email outboxes.
2. Test termination during provider I/O and document at-least-once delivery semantics.
3. Add idempotency support where external providers offer suitable keys or reconciliation APIs.
4. Run disposable Compose integration and failure-injection tests.
