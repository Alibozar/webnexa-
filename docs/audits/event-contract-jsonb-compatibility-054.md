# Phase 54 — Event contract validation compatibility

## CI findings
Phase 53's first CI run was still in progress when inspected. Review of the strict model revealed a second compatibility risk: global Pydantic strict mode can reject UUID strings when a JSONB payload is read back as a Python dictionary. The producer serializes UUIDs to JSON strings, so the consumer must accept those canonical UUID strings while rejecting boolean schema versions.

## Changes
- Removed global strict mode from the envelope model to preserve normal UUID parsing from JSONB dictionaries.
- Added a dedicated before-validator for `schema_version` that requires `type(value) is int`; this explicitly rejects booleans.
- Added a JSON serialization round-trip test proving UUID strings written by the producer can be parsed by the dispatcher.
- Retained `extra="forbid"`, frozen model behavior, UUID validation, producer literal, and payload shape.

## Verification
The earlier Phase 52 runs failed on boolean schema version:
- https://github.com/Alibozar/webnexa-/actions/runs/52957459037
- https://github.com/Alibozar/webnexa-/actions/runs/52957458972

Phase 54 commits require fresh CI completion. No claim of passing tests is made yet.

## Scope
This phase repairs the contract's Python/JSONB compatibility and adds a regression test. It does not yet implement a full concurrent-worker integration test. No production changes, deployment, feature-flag enablement, DNS change, or PR merge.
