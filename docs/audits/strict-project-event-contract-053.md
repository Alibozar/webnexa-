# Phase 53 — Strict event contract validation

## Finding from Phase 52 CI
The PostgreSQL-backed CI suites exposed one failing case: Pydantic accepted boolean `true` for the `schema_version: Literal[1]` field under the previous model configuration. Both backend suites reported 122 passed and 1 failed. This was a real contract-validation defect, not a PostgreSQL availability issue.

## Fix
Enabled strict validation in `ProjectEventEnvelopeV1` while retaining:
- frozen model behavior;
- rejection of unknown envelope fields;
- literal schema version 1;
- UUID validation;
- typed producer and data fields.

This prevents coercion of boolean values into integer-like schema versions and makes the wire contract stricter.

## Verification status
Phase 52 CI failure details:
- WEBNEXA CI: https://github.com/Alibozar/webnexa-/actions/runs/52957459037
- Application CI: https://github.com/Alibozar/webnexa-/actions/runs/52957458972

The failing test was `test_invalid_event_payload_is_rejected[payload1]`. The strict model fix is committed as Phase 53, but its CI must complete before it can be marked verified.

## Scope and limitations
This phase fixes the contract validation regression. It does not yet add real PostgreSQL concurrency/idempotency integration tests. No production migration, feature-flag enablement, deployment, DNS change, or PR merge was performed.
