# Phase 50 — Project event envelope validation

## Scope
Hardened validation at the notification dispatcher boundary. This phase does not change the outbox schema, enable the feature flag, deploy services, or alter production data.

## Changes
- Added a dedicated parser for the versioned project-event envelope.
- Requires an actual integer schema version equal to 1; boolean `true` is no longer accepted as version 1.
- Parses recipient identifiers as UUIDs before notification writes.
- Deduplicates recipients by parsed UUID, so equivalent UUID representations cannot enqueue duplicate rows for the same recipient.
- Rejects missing/empty recipients, malformed UUIDs, and non-object event data.
- Added unit coverage for valid deduplication and malformed envelope cases.

## Verification
GitHub Actions for the preceding Phase 49 commit completed successfully:
- Application CI: https://github.com/Alibozar/webnexa-/actions/runs/52955861737
- WEBNEXA CI: https://github.com/Alibozar/webnexa-/actions/runs/52955861744

The Phase 50 commits are new and their CI status must be checked separately. No claim is made that Phase 50 tests have passed until those workflows complete.

## Remaining limitations
- No PostgreSQL concurrency/lease integration test was executed in this phase.
- Delivery remains in-app notification row creation; this is not exactly-once email/Telegram delivery.
- The dispatcher and worker still run in the existing backend process topology; Notification is not yet an independently deployable microservice.
- `PROJECT_EVENT_OUTBOX_ENABLED` remains default-off. Enable only after environment-specific migration, secret/configuration, and operational verification.
- No production migration, deployment, DNS change, secret change, or PR merge was performed.
