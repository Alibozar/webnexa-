# Phase 28 — Outbox Worker, Retry & Recovery

## Delivered
- Async worker orchestration with configurable batch size and lease duration.
- Expired processing-event recovery hook.
- Stable idempotency key passed unchanged to the posting API on every attempt.
- Bounded exponential backoff and maximum-attempt/dead-letter signal.
- Invalid API responses and transport failures are treated as retryable failures.

## Repository requirements
The worker repository must atomically claim pending/failed rows and set processing plus lease_until in one transaction. It must recover expired processing rows, preserve attempt counters, and move exhausted rows to a terminal/dead-letter state. The Phase 27 schema needs lease_until and explicit dead-letter status (or a separate dead-letter table) before production use.

## Delivery semantics
Delivery is at-least-once. A worker may crash after remote acceptance but before local status update. Every retry MUST reuse the same idempotency key, and the receiving API must enforce it durably.

## Limitations
This phase provides worker orchestration and tests against a repository fake. It does not implement a concrete production worker repository, lease migration, scheduler/daemon, dead-letter persistence, or live API call. No database migration or deployment was run.
