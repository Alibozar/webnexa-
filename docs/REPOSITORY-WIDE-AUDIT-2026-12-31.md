# WEBNEXA — Repository-wide audit baseline

Date: 2026-12-31
Branch: main
Audited revision: e2965ebaa2d68bfcc7de9132d61a2ebcf2216a0b

## Scope reviewed
Repository tree (266 entries), public Next.js routes and shared components, API startup/configuration, authentication, lead intake, CRM, finance, document metadata, notification delivery/worker/ops endpoints, Alembic environment and migrations, test inventory, phase 21–34 outbox prototype directories, README files and the existing GitHub Actions workflow.

This is a source-level audit. No production service, production database, SMTP/Telegram provider or deployed website was accessed.

## Findings

### Critical / release blockers
1. **Public contact form is not connected.** The contact page explicitly identifies itself as a frontend prototype and renders a disabled submit button. The public lead API exists, but no form submission path connects it to CRM. Public customer acquisition is not operational end-to-end.
2. **Production security controls are incomplete.** Backend README records no refresh-token rotation, password reset, MFA, login rate limiting, account lockout, session revocation or general persistent audit events. Public lead intake has no rate limiter, CAPTCHA/bot detection, request-size limit or abuse monitoring.
3. **Document storage is not implemented.** Document versions are metadata/intents only (awaiting_storage); there are no file bytes, object storage, malware scanning or signed download URLs.
4. **External delivery is not fully operational.** Email/Telegram adapters, consent verification and worker exist, but domain events currently produce in-app notifications; outbound enqueue integration and production worker supervision/alerts are still missing. Requeue can result in duplicate delivery because delivery is at-least-once.
5. **Finance is not a statutory accounting system.** Existing finance routes provide quotes, invoices and manual payment records; no payment provider or statutory accounting ledger is connected. Phase 21–34 ledger/outbox work is located in separate phase directories and is not wired into the main FastAPI app or Alembic chain.

### High priority
6. **Root CI coverage is incomplete.** The only workflow is a phase-specific PostgreSQL outbox workflow; it does not run the main backend test suite, frontend lint or frontend production build. Its path filters omit phase34/**, despite Phase 34 containing test fixes.
7. **No lockfile is present at repository root.** The frontend package manifest has no npm/yarn/pnpm lockfile, so dependency resolution is not reproducible with npm ci.
8. **Localization is incomplete.** The shared home page content has Uzbek/Russian/English strings, but the contact page is hard-coded in Uzbek and several labels/links in page components are not drawn from locale dictionaries.
9. **Operational docs are inconsistent.** The backend README still describes earlier notification capabilities and says workers/preferences/external delivery remain future work, while later phase docs and root README describe those capabilities as implemented.
10. **No live end-to-end acceptance evidence.** Tests and a PostgreSQL CI workflow exist, but source-level presence of tests is not evidence that the main application, migrations, browser journeys, provider delivery or deployment work.

### Medium priority
11. **CRM authorization needs broader adversarial tests.** Sales scoping is present in selected lead operations, but client/activity/project relationships and every role-specific endpoint need systematic cross-tenant and role matrix tests.
12. **Notification operations lack a durable operator audit trail.** Requeue is permission-gated and conditional, but there is no persisted record of who requeued an item and why.
13. **Document version numbering can race.** The API reads max(version_number)+1; a unique constraint prevents duplicates but concurrent requests may fail instead of retrying safely.
14. **No production observability baseline.** Structured request correlation, metrics, alert thresholds, worker liveness/readiness and backup/restore drills are not demonstrated.

## Changes completed in this audit pass
- Added this repository-wide evidence-based audit report.
- Added a general CI workflow to run the backend tests and frontend lint/build on application changes.
- Updated backend documentation to align with current implemented notification features and clearly state remaining release blockers.

## Explicitly not claimed
- No claim that the project is production-ready.
- No claim that CI is green until GitHub Actions reports a successful run.
- No production migration, deployment, domain/DNS change, provider connection or external message send was performed.
- No real customer, performance or revenue data was fabricated.

## Recommended remediation sequence
A. Make root CI green and add reproducible dependency lockfiles.
B. Connect the trilingual contact form to the public lead endpoint with validation, consent, rate limiting and abuse controls.
C. Add auth hardening and a durable security audit trail.
D. Complete customer/project authorization matrix tests.
E. Implement secure object storage and file scanning for document versions.
F. Integrate outbound notification enqueue from domain events, operator audit and worker observability.
G. Decide whether ledger/outbox prototypes become a supported main-app module; consolidate their migrations and wire runtime only after accounting invariants and PostgreSQL integration tests pass.
H. Complete browser-level, migration, backup/restore, accessibility, SEO and production-readiness checks.
