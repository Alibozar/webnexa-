# Phase 51 — Permanent project-event failure handling

## Change
The project-event dispatcher now distinguishes invalid event data from transient processing failures. A `ValueError` raised by envelope validation or event-type mapping is treated as permanent and moves the claimed outbox row directly to `dead_letter`. Other exceptions continue through the bounded exponential retry policy.

## Why
Malformed payloads and unsupported event types will not become valid by retrying. Sending them through the retry schedule needlessly delays operator visibility and consumes worker cycles.

## Safety
- Completion remains guarded by the current claim token.
- Transient exceptions retain the existing retry schedule and maximum-attempt limit.
- The event is not silently marked published.
- This change does not enable the feature flag or change production state.

## Verification
Phase 50 CI passed on commit `b14dd8e1a8943e1223d1f7b9c324d0cd92fe6bd4`:
- WEBNEXA CI: https://github.com/Alibozar/webnexa-/actions/runs/52956145497
- Application CI: https://github.com/Alibozar/webnexa-/actions/runs/52956152172

Phase 51 CI is pending and must be checked independently.

## Limitations
No live PostgreSQL concurrency test was run in this phase. Permanent-failure classification currently relies on `ValueError` from validation/mapping paths; future validation errors should use a dedicated exception type to avoid broad classification. The worker remains part of the current backend deployment and is not an independently deployed notification microservice.
