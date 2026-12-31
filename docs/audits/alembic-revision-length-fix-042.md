# Phase 42 — Alembic revision identifier compatibility

Date: 2026-12-31

## Finding
The Application CI backend job failed during disposable PostgreSQL migration validation. PostgreSQL rejected Alembic's version update because revision identifiers exceeded the default `alembic_version.version_num VARCHAR(32)` capacity:
`value too long for type character varying(32)`.

## Changes
Shortened the revision identifiers while preserving migration order and schema operations:
- `0018_verify_email_outbox`
- `0019_verify_outbox_leases`
- `0020_notification_leases`

Updated each migration's `revision` and `down_revision` references consistently. No schema operation was changed.

## Verification
- Confirmed the original failing CI log and exact PostgreSQL error.
- Confirmed frontend job passed in the failed Application CI run.
- Revisions were shortened to fit within 32 characters.
- CI runs triggered by the first two sequential commits were cancelled as newer commits arrived.
- The final branch head is `7cc56adc90362264c08a3f05f81b562cea772589`. A completed CI run for this exact final head has not yet been observed.
- Migration upgrade/downgrade and backend tests therefore remain unverified after this fix.

## Safety / deployment
No production database migration, deployment, PR merge, DNS change, or secret operation was performed. Keep production NO-GO until final-head CI passes and operational prerequisites are verified.
