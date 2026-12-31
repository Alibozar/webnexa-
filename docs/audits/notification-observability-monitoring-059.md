# Phase 59 — Notification observability and monitoring

## CI correction carried forward
The Phase 58 backend CI failure was traced to a test double that returned the notification row without honoring the claim-token predicate. The fake session now inspects the compiled SQL parameters and only returns the row when the supplied token matches. This corrects the test harness; production claim-token logic was not changed.

## Observability changes
- Worker emits an error-level log when a notification enters dead-letter.
- Worker emits a warning when a notification is scheduled for retry.
- Worker emits a warning when the claim is lost before completion.
- Existing batch summary logs continue to report per-outcome counts for notification, project-event, and verification-email batches.

## Operational notes
Logs are the current observability surface; this phase does not add a public metrics endpoint or external monitoring integration. No sensitive message body, destination address, or credentials are logged.

## Verification
Phase 58 exposed one failing test (133 passed, 1 failed). The failure was in the fake DB session used by the stale-token test and has been corrected. Latest CI for the correction and Phase 59 changes is pending.
