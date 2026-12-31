# Phase 40 — Verification email outbox lease hardening

## Scope
The verification-email worker previously held a PostgreSQL row lock while awaiting SMTP. This phase adds expiring claims so provider I/O runs after the claim transaction commits.

## Changes
- Added nullable `claim_token` and `claimed_until` fields to `verification_email_outbox`.
- Added Alembic migration `0019_verification_email_outbox_leases`.
- Worker claims one due row under `FOR UPDATE SKIP LOCKED`, stores a random claim token and a 120-second lease, then commits before decrypting/sending.
- Completion and retry updates are guarded by both row ID and claim token. A worker whose lease was reclaimed cannot overwrite the newer worker's state.
- Expired claims become eligible for another worker. Successful delivery and dead-letter transition clear encrypted token ciphertext.

## Delivery semantics and risks
- Delivery remains **at-least-once**, not exactly-once. If SMTP accepts a message and the worker crashes before the database records delivery, the lease can expire and another worker may send it again.
- The 120-second lease is a fixed default. SMTP calls that exceed it can overlap with a reclaimed attempt. A future improvement should use a provider timeout shorter than the lease or a renewable lease/heartbeat.
- A claim can remain unavailable until lease expiry after a worker crash.
- This phase changes the verification-email outbox only. The general notification dispatcher still performs provider I/O while its notification row is locked and requires a separate refactor.
- PostgreSQL concurrency and crash-recovery integration tests have not yet been executed. The migration has not been run against production.

## Required verification before production
1. Run backend unit tests and lint/type checks in CI.
2. Run PostgreSQL integration tests covering simultaneous claims, lease expiry/reclaim, stale claim completion, retry, and dead-letter.
3. Verify SMTP timeout is below the lease duration or implement lease renewal.
4. Back up the database and review migration `0019_verification_email_outbox_leases` before applying it.
5. Configure the Fernet key securely on the host; never commit or paste it into chat.
6. Do not deploy until CI and staging verification pass.

## Status
Implementation committed to `fix/audit-remediation-2026-12`. Production migration/deployment: **not performed**. Production readiness: **NO-GO pending verification**.
