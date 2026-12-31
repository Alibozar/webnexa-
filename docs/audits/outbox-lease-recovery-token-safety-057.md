# Phase 57 — Outbox lease recovery and claim-token safety

## Scope
Expanded PostgreSQL integration coverage for project event outbox worker leases.

## Tests added
- Expired lease is eligible for a new claim.
- Reclaiming an event issues a different claim token.
- A stale token cannot complete an event after it has been reclaimed.
- The current token can complete the event successfully.
- Existing parallel-claim and active-lease exclusion coverage remains.

## Verification
Phase 56 CI passed on commit `649710d5419f43bae80a8a926351ff25ad077434`.
Phase 57 tests and this report are committed; the latest CI run is pending and must pass before this phase is considered verified.

## Boundaries
This phase tests database lease recovery and token fencing. It does not guarantee exactly-once external side effects. Notification writes are protected separately by idempotency keys and database uniqueness.
