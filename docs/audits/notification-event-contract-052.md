# Phase 52 — Shared notification event contract

## Scope
Introduced a typed, versioned internal contract for project events consumed by the notification dispatcher. Both producer and consumer now use the same Pydantic v1 envelope.

## Contract
- `schema_version`: literal integer 1.
- `producer`: `project-service`.
- `aggregate_id`: UUID.
- `recipient_ids`: at least one UUID; consumer deduplicates while preserving first-seen order.
- `data`: JSON object.
- Unknown envelope fields are rejected.

## Implementation
- Added `backend/app/services/project_event_contracts.py`.
- Updated the producer to serialize `ProjectEventEnvelopeV1` in JSON mode.
- Updated the dispatcher to validate with the same model before notification writes.
- Updated dispatcher unit cases for required envelope fields, unsupported producer, malformed IDs, wrong schema version, and recipient deduplication.

## Verification
Phase 51 completed successfully on commit `94ea8bfc605cce2b62feb38c050e331510b0a75f`:
- WEBNEXA CI: https://github.com/Alibozar/webnexa-/actions/runs/52956474213
- Application CI: https://github.com/Alibozar/webnexa-/actions/runs/52956474025

Phase 52 CI is pending and will be checked separately. No live PostgreSQL integration or concurrency test is claimed.

## Boundaries and remaining work
This is an in-process shared contract, not a network API and not an independently deployed notification service. The worker still uses the shared application database. No broker, separate database, deployment, production migration, feature-flag enablement, DNS change, or PR merge was performed.
