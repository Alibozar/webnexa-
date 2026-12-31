# WEBNEXA — Phase 20: Posting Safety Controls

## Scope
Phase 20 adds deterministic helpers for safe operational posting workflows:

- Stable idempotency key generation from source type, source ID, event type and version.
- Canonical payload fingerprints to detect a key reused with changed content.
- Accounting-period open/closed validation.
- Reversal-line generation that swaps debit and credit while preserving original input.

## Safety and integration requirements
These helpers do not themselves persist idempotency records or enforce database uniqueness.
A production API must store the idempotency key and payload fingerprint in the same database
transaction as journal creation/posting, protected by a unique constraint. Concurrent duplicate
requests must resolve to the original result or a conflict, never create a second journal.

Reversal generation only prepares a new opposite journal payload. It does not modify or delete
the original posted journal. The caller must require an explicit reason, validate that the
original journal is posted, ensure the reversal date is in an open accounting period, and link
the reversal entry to its original entry. Period validation must be repeated inside the write
transaction to avoid a close/post race.

## Tests
Focused tests cover stable keys, key version validation, closed periods, reversal symmetry,
invalid/unbalanced source journals, payload fingerprints and mismatched reuse.

## Not included
- Database idempotency table/unique constraint.
- HTTP middleware or endpoint wiring.
- Atomic operational event-to-journal transaction.
- Reversal endpoint and original/reversal foreign-key relationship.
- Production migration or deployment.
