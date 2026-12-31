# WEBNEXA Skills Framework 2.0 — Repository Alignment Audit

- Audit date: 2026-12-31
- Repository: Alibozar/webnexa-
- Branch reviewed: fix/audit-remediation-2026-12
- Reviewed tree commit: cd21815796e20c1c19da50990ebb0a9a18ae3da3
- Scope: Skills Framework 2.0 structure and its fit to the current repository.
- Mode: Read-only repository inspection; no application code changed.

## Executive result

The Skills archive contains 27 individual SKILL.md files and 33 files in total. The package structure is internally consistent at a basic level, but it is not yet a complete repository-specific engineering framework. Several domain skills are named in the master plan but do not have their own detailed SKILL.md instructions. The framework also needs a clearer distinction between current repository capabilities and future target architecture.

## Evidence from the repository

1. backend/app/main.py mounts auth, leads, CRM, projects, finance, delivery, portal, documents, notifications and notification-verification routers in one FastAPI application.
2. docker-compose.yml defines one API service and separate notification-delivery, project-event and verification-email worker containers. The workers build from the same backend context.
3. backend/app/core/security.py contains password hashing and JWT issue/decode behavior; this is current identity-related code inside the shared backend, not evidence of an independent Identity Service.
4. backend/app/core/permissions.py defines role permissions in the shared application.
5. backend/app/models/billing.py contains Quote, QuoteItem, Invoice and Payment models with foreign keys to shared client/project/user records.
6. backend/app/models/documents.py contains project document metadata, document versions and document audit events. The repository README states production object storage is not connected.
7. Notification delivery, project event dispatch and verification email workers use shared backend modules and database infrastructure. Separate processes/containers therefore do not yet establish independent service ownership.
8. The repository README identifies outstanding production supervision, alerts, operator audit trail, abuse rate limits, legal/privacy review and runtime verification. It also states no production payment gateway or object storage is connected.

## Findings

### F-01 — Missing domain-specific skill modules
The framework's master catalogue refers to CRM, Project, Task, Organization, RBAC, Document, Reporting, Integration and Search engineering, but these domains do not all have dedicated detailed skill files. This makes skill routing less actionable.

### F-02 — Current-state and target-state are insufficiently separated
The framework lists future services as if they were established project components. It must label each capability as current, partial, planned or not evidenced.

### F-03 — Microservice readiness criteria need repository-specific checks
The current workers share backend source and database ownership. The Skills must explicitly prevent treating worker process separation as completed microservice extraction.

### F-04 — Finance, Billing and Payment are over-grouped
The repository currently has quote, invoice and payment records, but no evidence in the inspected files of a connected payment gateway. Skills must separate internal finance records, billing lifecycle and external payment-provider integration, while allowing a modular monolith boundary until justified.

### F-05 — Document storage boundary is incomplete
Document metadata and version records exist, but object storage is not connected according to README. Document skills must require storage lifecycle, malware/content validation, access control, retention and restore design before production readiness.

### F-06 — Operational and compliance work must remain explicit
The README identifies privacy/legal review, retention/deletion, production supervision, alerts and abuse rate limits as outstanding. These should be explicit acceptance gates, not implied by generic security instructions.

## Repository-to-skill mapping

| Repository capability | Current evidence | Skill routing | Migration note |
|---|---|---|---|
| FastAPI API and routers | backend/app/main.py | Backend, API, Enterprise Architecture | Current shared application |
| Authentication/JWT | core/security.py, auth router | Identity, Cybersecurity | Not an independent service |
| Roles/permissions | core/permissions.py | RBAC, Zero Trust | Shared application policy |
| CRM/leads | crm.py, leads.py | CRM, Product Analysis | Domain boundary requires audit |
| Projects | projects.py | Project/Task | Project events already exist |
| Finance/quotes/invoices/payments | finance.py, billing.py | Finance, Billing, Payment | Gateway integration not evidenced |
| Documents | documents.py, documents.py model | Document | Object storage not connected |
| Notifications | notification routers, worker, delivery attempts | Notification, Distributed Systems | Separate worker containers, shared backend/data |
| Verification email | verification outbox worker | Identity, Notification | Ownership decision required |
| Project event dispatch | project event worker/outbox | Project, Notification, Distributed Systems | Cross-domain data ownership needs staged redesign |
| Frontend | Next.js/TypeScript per README | Frontend, API | Route through gateway after gateway exists |
| CI and containers | GitHub workflows, Dockerfiles, Compose | DevOps, DevSecOps, Release | CI evidence must be checked per commit |

## Required corrections to Skills Framework

1. Add dedicated domain instructions for CRM, Project/Task, Document, Reporting, Integration, Search, Organization/User and RBAC.
2. Add a repository capability register with statuses: CURRENT, PARTIAL, PLANNED, NOT EVIDENCED.
3. Require evidence references (path, commit, test or workflow) for all repository-specific claims.
4. Add a service extraction gate: independent deployable artifact, owned data/migrations, versioned contracts, failure isolation, independent CI and operational runbook.
5. Treat database separation as an ownership and access-control decision; separate PostgreSQL servers are not mandatory by default.
6. Require legal/privacy approval for personal-data processing and retention/deletion before enabling production lead intake.
7. Require storage integration and file-security review before marking Document Service production-ready.
8. Require payment-provider integration, webhook verification and reconciliation tests before claiming online payment capability.
9. Keep current state separate from target state in diagrams, reports and progress dashboards.

## Recommended next sequence

1. Complete Notification Service reconciliation and boundary audit.
2. Define the Notification Service API/event contracts and ownership boundary.
3. Decide whether verification email belongs to Identity or Notification.
4. Extract Identity only after token/session compatibility and migration strategy are tested.
5. Extract CRM, Project/Task and Document based on observed data ownership.
6. Separate Finance, Billing and Payment only after accounting and provider requirements are defined.
7. Add Reporting, Integration and Search only when actual product requirements justify independent services.

## Limitations

- This audit reviewed repository tree, README, Compose, API registration, selected security/domain models and worker implementation files at the recorded commit.
- It is not a complete line-by-line audit of every source file, test, workflow log or production environment.
- No production environment, live payment gateway, object storage or SSH server was accessed.
- No code, database, deployment or pull request was modified.

## Conclusion

Skills Framework 2.0 is a useful baseline, but it should be updated to a repository-aligned 2.1 package before being treated as the authoritative engineering standard. The most important correction is to distinguish current shared-backend capabilities from future independent microservices and require evidence at every migration gate.
