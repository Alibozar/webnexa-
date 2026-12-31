# WEBNEXA Test Architecture and QA Strategy
**Document ID:** QA-ARCH-001  
**Status:** Proposed quality baseline based on inspected repository files  
**Repository:** Alibozar/webnexa-  
**Branch:** fix/audit-remediation-2026-12

## 1. Purpose

Define a repeatable verification strategy for the current Next.js frontend and FastAPI backend, and provide quality gates for the planned service-oriented architecture. This document is a test plan, not evidence that the tests already exist or pass.

## 2. Current repository evidence

Inspected files:
- Root `package.json` defines `dev`, `build`, `start`, and `lint` scripts. The frontend uses Next.js 16, React 19, TypeScript 5.9, and ESLint 9.
- `backend/requirements.txt` includes FastAPI, SQLAlchemy, asyncpg, Pydantic, Alembic, PyJWT, pwdlib, python-multipart, and httpx.
- No `backend/pytest.ini`, `backend/pyproject.toml`, `backend/tests/conftest.py`, `.github/workflows/ci.yml`, or `.github/workflows/tests.yml` was found at those exact paths on the inspected branch.

This limited file check does not prove that no tests or workflows exist elsewhere. It does show that the checked paths do not provide an established pytest configuration or CI workflow. Pytest and a frontend test runner are not listed in the inspected dependency/script declarations.

## 3. Quality principles

1. Test behavior at the lowest practical layer, then verify important user journeys end to end.
2. Prioritize authorization boundaries, finance correctness, data integrity, and document handling.
3. Keep tests deterministic: isolate database state, freeze time where needed, and avoid live external services.
4. Make every defect reproducible with a regression test.
5. Treat a green build as necessary but not sufficient for production approval.
6. Keep test data synthetic; never copy production secrets or personal data into CI.

## 4. Test pyramid

### 4.1 Unit tests
Test pure functions and isolated business rules:
- Password policy and token encode/decode behavior.
- Permission mapping for every role.
- Quote/invoice/payment validation and state transitions.
- Ownership and relationship validation helpers.
- Verification-token digest, expiry, and one-time-use rules.
- Frontend formatting, validation, locale content, and reusable UI behavior.

### 4.2 Backend integration tests
Run FastAPI routes against an isolated test database and dependency overrides:
- Authentication: valid/invalid credentials, inactive users, malformed/expired JWT.
- RBAC: allow/deny matrix for all roles and permissions.
- BOLA/IDOR: cross-client, cross-project, and cross-document access.
- Leads, CRM, projects, finance, portal, delivery, and document routes.
- Notification verification and webhook authentication.
- Database constraints, transaction rollback, uniqueness, and concurrency-sensitive behavior.

Use a disposable PostgreSQL instance for tests where PostgreSQL behavior matters. SQLite may be useful for selected fast unit tests but must not be treated as a substitute for PostgreSQL integration coverage.

### 4.3 Frontend component and integration tests
Test:
- Locale routing and Uzbek/Russian/English content.
- Navigation, forms, validation, consent checkbox, and error/success states.
- Responsive layout and keyboard accessibility.
- API error handling, loading states, and unauthorized-session behavior.
- SEO metadata, sitemap, robots policy, and noindex pages.

### 4.4 End-to-end tests
Automate critical user journeys in a browser:
1. Visitor opens localized home, services, pricing, and contact pages.
2. Visitor submits a valid and invalid lead form.
3. Authorized staff signs in and views permitted CRM/project data.
4. Staff creates/updates a project within allowed ownership rules.
5. Accountant creates a quote and invoice with consistent client/project/currency/amount data.
6. Client can access only their own portal records.
7. Document upload/version/download flows enforce access and validation.

Use dedicated test accounts and synthetic records. Never run destructive E2E tests against production.

## 5. Priority test matrix

| Area | Critical scenarios | Priority |
|---|---|---|
| Authentication | Invalid password, inactive user, token expiry/signature failure, login throttling | P0 |
| Authorization | Role matrix, cross-client and cross-project access, privilege escalation | P0 |
| Finance | Client/project mismatch, quote acceptance, invoice/payment consistency, idempotency | P0 |
| Documents | Unauthorized access, invalid filename, oversized file, unsafe content, version ownership | P0 |
| Notifications | Expired/consumed token, invalid webhook secret, request-limit concurrency | P1 |
| Leads/CRM | Validation, duplicate handling, assignment and ownership | P1 |
| Frontend forms | Required fields, consent, localization, server error handling | P1 |
| SEO/accessibility | Metadata, sitemap, robots, keyboard and semantic checks | P2 |
| Performance | API latency, concurrent traffic, DB pool behavior, frontend load | P1 before launch |

## 6. Security-focused test cases

- A client user cannot read or mutate another client's projects, invoices, documents, or portal data by changing an identifier.
- A developer cannot access an unassigned project if assignment is required by policy.
- A user cannot grant themselves a higher role through request payload manipulation.
- A disabled user cannot continue using protected APIs.
- Expired, malformed, wrongly signed, or unsupported-algorithm JWTs are rejected.
- Login throttling is enforced across repeated failures and cannot be bypassed by trivial username/IP variations.
- Concurrent verification requests cannot exceed the configured limit due to a race condition.
- Webhook requests without the correct secret are rejected; replayed/consumed verification tokens cannot be reused.
- File names, declared MIME types, actual file content, and file sizes are validated server-side.
- Logs do not contain passwords, raw tokens, authorization headers, or secret values.

## 7. Finance and data-integrity tests

- Quote and invoice client/project relationships must agree.
- Invoice creation must require the correct accepted quote state where policy requires it.
- Quote, invoice, and payment currency and amount consistency must be enforced.
- Duplicate payment requests with the same idempotency key and same payload must not double-post.
- Reuse of an idempotency key with different details must be rejected.
- Paid invoices or invoices with recorded payments cannot be cancelled unless an approved reversal workflow exists.
- Monetary calculations use decimal database types and avoid binary floating-point arithmetic.
- Invalid state transitions are rejected and recorded.

## 8. Performance and resilience testing

Before public launch:
- Establish baseline latency and throughput for key endpoints.
- Load-test login, lead submission, project listing, finance reads, and document metadata endpoints.
- Test database connection-pool saturation and slow-query behavior.
- Test rate-limit behavior under concurrent load.
- Test dependency timeouts and provider outages for email/Telegram integrations.
- Verify graceful error responses and that failed external calls do not leave partial or inconsistent database state.
- Define target SLOs, peak concurrency, and load profile with business input; do not invent thresholds.

## 9. CI quality gates

Recommended pipeline stages:
1. Checkout and dependency installation with lockfile/reproducible versions.
2. Formatting and lint checks.
3. Static type checks.
4. Backend unit tests.
5. Backend integration tests against PostgreSQL.
6. Frontend unit/component tests.
7. Production frontend build.
8. Security/dependency and secret scanning.
9. API contract and migration checks.
10. E2E smoke tests in an isolated preview environment.
11. Publish test reports and coverage artifacts.

Pull requests should fail on test failures, lint/type errors, migration drift, leaked secrets, or unresolved critical/high security findings. Coverage percentages should be set after a baseline exists; coverage alone is not a quality guarantee.

## 10. Suggested tooling (not yet confirmed installed)

- Backend: pytest, pytest-asyncio, HTTPX, coverage.py, and a PostgreSQL test service.
- Frontend: Vitest or Jest with Testing Library; Playwright for E2E.
- Static/security: Ruff or equivalent Python linting, mypy or pyright where adopted, ESLint, TypeScript compiler, dependency scanning, secret scanning, and SAST.
- Performance: k6 or Locust.
- CI: GitHub Actions or the team's approved CI provider.

Tool selection and dependency additions require implementation work and compatibility verification.

## 11. Release acceptance checklist

A release candidate is eligible for production review only when:
- Required unit, integration, and E2E suites pass in CI.
- P0 authorization, finance, and document-security tests pass.
- Database migrations apply cleanly and rollback/recovery is documented.
- No unresolved critical/high security findings remain without formal risk acceptance.
- Production build and type/lint checks pass.
- Observability, backup, restore, and rollback procedures are verified.
- Manual QA signs off on responsive behavior, localization, and accessibility.
- Deployment configuration has been checked without exposing secrets.

## 12. Implementation boundary and next actions

This commit adds QA strategy documentation only. It does not add test code, dependencies, fixtures, CI workflows, or run any tests.

Recommended implementation order:
1. Establish pytest configuration and isolated PostgreSQL fixtures.
2. Add authentication and RBAC regression tests.
3. Add cross-client/project BOLA tests.
4. Add finance and document regression tests.
5. Add frontend test runner and critical component tests.
6. Add CI workflow with lint, typecheck, build, and automated tests.
7. Add Playwright smoke tests and performance baseline.
