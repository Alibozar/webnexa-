# WEBNEXA — Phase 17 files

This directory contains the Phase 17 receivables/payables calculation module,
tests, documentation, supplier model additions, and Alembic migration.

## Files
- backend/app/receivables_payables.py — aging and outstanding-balance helpers.
- backend/app/models_phase17_snippet.py — model definitions to merge into the
  main backend/app/models.py (the integrated local source already contains them).
- backend/migrations/versions/0010_receivables_payables.py — migration following
  0009_bank_reconciliation.
- backend/tests/test_receivables_payables.py — helper tests.
- docs/PHASE-17-RECEIVABLES-PAYABLES.md — scope and limitations.

## Integration status
The full local working tree contains the supplier models and migration. The
GitHub phase17 folder is a phase artifact bundle, not yet a standalone complete
application. Customer receivable calculation helpers are present, but customer
collection endpoints, supplier payment APIs, and a dedicated UI are not
implemented. No production migration or deployment has been run.
