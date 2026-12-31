# WEBNEXA Enterprise — Phase 20

Phase 20 adds posting safety controls: idempotency key/fingerprint helpers, accounting-period
validation, and safe reversal-line generation. See `docs/PHASE-20-POSTING-SAFETY-CONTROLS.md`.

Run backend tests from `backend/` with `PYTHONPATH=. pytest -q`.

**Integration note:** these are tested pure helpers. Database-level idempotency, API wiring,
reversal persistence and atomic event-to-journal posting remain future integration work.
No production database migration or deployment is included.
