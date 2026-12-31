# WEBNEXA — Microservices Architecture Blueprint (Phase 43)

**Status:** Architecture proposal; not an implementation or deployment authorization.  
**Repository:** `Alibozar/webnexa-`  
**Branch:** `fix/audit-remediation-2026-12`  
**Baseline commit:** `1c0e28069de212af385bc8ca9b01cf48148a2c53`

## 1. Executive decision

The target is a service-oriented system with independently deployable business services, explicit API/event contracts, and service-owned data. The current application is still a modular monolith: one FastAPI application mounts the domain routers, one SQLAlchemy engine/session factory is shared, and the Compose stack has one PostgreSQL database service for the backend.

Do not split code by merely creating more containers that continue sharing all tables. A service is considered extracted only when it owns its persistence and deployable lifecycle, and other services access its data through versioned contracts or published events.

## 2. Current-state evidence

Observed in the baseline source:

- `backend/app/main.py` imports and mounts health, leads, auth, CRM, projects, finance, delivery, portal, documents, notifications and notification-verification routers in one FastAPI process.
- `backend/app/db.py` exposes one async SQLAlchemy engine and `SessionLocal`.
- `backend/app/models/__init__.py` registers user, lead, client, project, billing, contract, portal, document and notification models in the same metadata registry.
- `docker-compose.yml` defines `db`, `api`, `worker` and `web`; the backend API and worker share the same PostgreSQL service.
- Existing workflows cross current module boundaries. For example, project operations call workflow-notification helpers; finance validates client/project references; documents validate project ownership; authentication loads users from the shared database.

Consequently, independent deployment or database ownership cannot be claimed today.

## 3. Target service catalogue

| Service | Responsibilities and owned data | Initial contract surface |
|---|---|---|
| API Gateway / BFF | Public entry point, routing, request limits, correlation IDs; no business tables | Routes requests to internal service APIs |
| Identity & Access | Users, credentials, sessions/tokens, roles, permission policy | `/v1/auth/*`, internal token/JWKS and identity lookup contract |
| CRM | Leads, clients, CRM activities, assignment and sales pipeline | `/v1/leads/*`, `/v1/crm/*` |
| Project Management | Projects, tasks, assignments, project lifecycle | `/v1/projects/*` |
| Finance | Quotes, quote items, invoices, payments, financial status and ledger/audit records | `/v1/finance/*` |
| Document Management | Document metadata, versions, storage references, document audit events | `/v1/documents/*` |
| Notification | Preferences, verified destinations, delivery queue/outbox, delivery attempts and provider adapters | `/v1/notifications/*`; internal event consumer |
| Web Frontend | Next.js UI and locale-specific presentation | Calls gateway only; no direct service/database access |

Health/observability endpoints should be provided per service. Delivery and client portal capabilities require a domain ownership decision during detailed design: delivery may belong to Project Management initially; portal is a client-facing API composition capability and should not become a second owner of CRM/project/document records.

## 4. Data ownership and integrity rules

1. Each service owns its schema and migrations. No service may read or write another service's tables directly.
2. Cross-service references use stable opaque IDs. A local read model may cache required display data, but it is not the source of truth.
3. CRM owns client identity. Project Management stores the CRM client ID as an external reference and validates it through a contract, not a cross-database foreign key.
4. Finance owns quote/invoice/payment records. It stores client and project IDs as external references and validates eligibility through APIs or versioned events. Financial snapshots needed for legal records are persisted with the transaction.
5. Document Management owns document metadata/version state and storage object references. Project association is an external project ID; access decisions require a trusted authorization contract.
6. Identity owns users and access policy. Other services validate signed access tokens and apply service-local authorization rules; they do not query Identity's database.
7. Notification owns delivery state and preferences. Producers publish events or call its enqueue API; providers are invoked only by notification workers.
8. No distributed transaction across services. Use local ACID transactions, transactional outbox, idempotent consumers, and compensating workflows where required.
9. Database migrations run per service. Production migration execution must be a separately controlled release step, not an implicit side effect of every service replica starting.

## 5. Synchronous and asynchronous communication

**Synchronous HTTP** is for user-facing queries and commands that require an immediate response: authentication, CRUD, permission-sensitive reads, and validations whose result is needed before proceeding.

**Asynchronous events** are for notifications, audit propagation, analytics projections, and non-blocking downstream work. Initial event envelope:

```json
{
  "event_id": "uuid",
  "event_type": "project.status_changed",
  "event_version": 1,
  "occurred_at": "RFC3339 timestamp",
  "producer": "project-service",
  "correlation_id": "uuid",
  "aggregate_id": "uuid",
  "payload": {}
}
```

Minimum event rules: immutable event IDs, schema versioning, consumer idempotency, bounded retries, dead-letter handling, replay procedure, correlation IDs, and no secrets or unnecessary personal data in payloads.

Candidate events:
- `crm.lead.won.v1`
- `crm.client.updated.v1`
- `project.created.v1`
- `project.status_changed.v1`
- `finance.quote.accepted.v1`
- `finance.invoice.issued.v1`
- `document.version.available.v1`
- `notification.delivery.failed.v1`

Event names are proposals, not implemented contracts.

## 6. Recommended extraction sequence

| Stage | Deliverable | Exit criteria |
|---|---|---|
| 0. Foundation | Service boundaries, dependency map, API/event schemas, threat model, data classification | Reviewed contracts and approved migration plan |
| 1. Notification | Independent notification API/worker and owned DB; outbox/event consumer | Idempotency, retry, lease, provider timeout and failure tests pass |
| 2. Document | Independent document metadata API and storage adapter | Project authorization contract and storage lifecycle verified |
| 3. Identity | Identity service and token/JWKS validation library | Key rotation, revocation strategy, service authorization tests pass |
| 4. CRM | CRM service and owned database | Client/lead flows work without cross-service SQL |
| 5. Project | Project service and owned database | Project lifecycle and CRM references use contracts/events |
| 6. Finance | Finance service and owned database | Quote/invoice consistency and audit trail preserved |
| 7. Gateway & hardening | Gateway policies, observability, resilience and capacity tests | End-to-end SLO and security acceptance tests pass |

Notification and Document are candidates for early extraction because their boundaries can be isolated, but the final sequence must be confirmed by dependency and operational risk analysis. Identity has broad dependencies, so it should not be extracted casually as the first code move.

## 7. Deployment topology (target)

- One container/image and release pipeline per service.
- Private internal network for service-to-service traffic; only gateway/web ingress exposed.
- One database/schema owner per service. Separate database instances may be used where operationally justified; logical database/user isolation is the minimum transition step, not a permanent excuse for shared-table access.
- Message broker with durable queues/topics and dead-letter support.
- Object storage for document bytes; relational DB stores metadata and object references.
- Centralized structured logs, metrics, traces, health/readiness checks and alerting.
- Secrets supplied at runtime through the approved secret-management mechanism; never committed to Git.
- Local development Compose may run all services, but production scaling and migration execution must be independently controllable.

## 8. Security and reliability requirements

- Authenticate external traffic at the gateway and validate identity at each service; do not trust caller-supplied user IDs or role headers.
- Service-to-service authentication with short-lived credentials and least privilege.
- TLS at ingress and for service/database links where the deployment environment supports it.
- Explicit CORS only at the browser-facing edge.
- Per-service request limits, timeouts, bounded retries with jitter, circuit breakers where appropriate, and bulkheads.
- Idempotency keys for financial commands and event consumers.
- PII minimization, retention/deletion policy, access audit, and data residency/legal review.
- Backups and restore drills per owned database; document object backup and reconciliation.
- No secrets, tokens, or document contents in logs/events.

## 9. Migration strategy

Use a strangler migration, not a big-bang rewrite:

1. Freeze the current baseline and retain the current modular monolith as the fallback.
2. Add contract tests around existing route behavior before moving code.
3. Introduce an anti-corruption adapter for the first extracted domain.
4. Backfill the new service store with checksums/count reconciliation.
5. Route a controlled slice of traffic to the new service; compare behavior and monitor.
6. Move writes only after ownership and consistency checks are proven. Avoid dual writes without an outbox.
7. Cut over reads, monitor, then retire the old code/table access only after a rollback window.
8. Repeat domain by domain. Keep rollback procedures and compatibility windows explicit.

## 10. Phase 43 scope and non-scope

**Completed by this document:** proposed service boundaries, initial API surfaces, data ownership rules, event envelope, extraction sequence, deployment topology and migration principles.

**Not completed:** no service code was extracted; no databases or broker were provisioned; no API routes were changed; no production migrations, secrets, deployments, DNS or infrastructure were touched. This blueprint is a proposal and requires review against the full repository and business workflows before implementation.

## 11. Next phase

Phase 44 should produce a verified domain dependency and data-ownership matrix from every model, foreign key, route, service helper and workflow. It should identify all cross-domain transaction paths and define the first extraction candidate with acceptance tests. Do not start service extraction until this matrix and the rollback plan are reviewed.
