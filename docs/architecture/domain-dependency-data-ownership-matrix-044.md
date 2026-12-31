# WEBNEXA — Domain Dependency & Data Ownership Matrix (Phase 44)

**Repository:** `Alibozar/webnexa-`  
**Inspected ref:** `3c9a59e25d9b12b37b496e75ce1239c9dfcadeaa`  
**Branch:** `fix/audit-remediation-2026-12`  
**Mode:** read-only architecture audit; no runtime/code/schema changes.

## 1. Executive result

The current backend is a modular monolith, not a set of independently deployable services. The inspected FastAPI application mounts CRM, auth, projects, finance, documents, portal, notifications and other routers in one process. A single SQLAlchemy engine/session factory and one model registry are used. The inspected Compose topology has one PostgreSQL service shared by API and worker.

The strongest domain boundary visible in the model layer is:
- CRM: leads, clients, CRM activities.
- Identity: users, login attempts, notification destination verification.
- Project delivery: projects, tasks, portal comments, contracts and work orders.
- Finance: quotes, quote items, invoices and payments.
- Documents: project documents, versions and audit events.
- Notifications: notification records, preferences, verification challenges, delivery outboxes and Telegram webhook deduplication.

These are candidate ownership boundaries, not yet independent services. Existing foreign keys and direct ORM lookups cross several boundaries.

## 2. Evidence-based ownership matrix

| Domain candidate | Tables/models | Current ownership evidence | Cross-domain coupling | Suggested future owner |
|---|---|---|---|---|
| Identity & access | users, login_attempts | Auth routes query User; login throttle uses LoginAttempt; many tables reference users | User is referenced by CRM, projects, finance, documents and notifications; User also contains client linkage and notification destination fields | Identity service owns user identity, credentials, roles and account status |
| CRM | leads, clients, crm_activities | CRM routes operate on Lead, Client and CRMActivity | Lead references User and Client; CRM activities reference Lead, Client and User; Project and Finance use CRM entities | CRM service owns leads, clients and CRM activity history |
| Project delivery | projects, project_tasks, contracts, work_orders, portal_comments | Project route owns project/task flows; contract/work-order tables are project-scoped | Project references Client, Lead and User; portal comments reference Project and User; Finance, Documents and workflow notifications depend on Project | Project service owns project lifecycle, tasks, contracts, work orders and portal project collaboration (subject to product boundary confirmation) |
| Finance | quotes, quote_items, invoices, payments | Finance routes own quote/invoice/payment workflows and transaction rules | Quote/Invoice reference Client, Project and User; finance route directly loads Client and Project to validate relationship | Finance service owns all financial records and financial state transitions |
| Documents | project_documents, document_versions, document_audit_events | Documents route owns document/version/audit creation and reads | Documents reference Project and User; route directly loads Project to enforce developer/client access | Document service owns metadata, versions and audit trail; Project access must be via a defined contract |
| Notifications | notifications, notification_preferences, notification_verification_challenges, verification_email_outbox, telegram_webhook_updates | Notification routes/services and worker own enqueue/delivery/verification records | Notification recipient and preference/challenge records reference User; workflow_events directly queries User and inserts Notification in caller transaction | Notification service owns preferences, delivery state, challenges and outboxes; Identity supplies destination/account facts through contract/events |

## 3. Verified foreign-key graph

The following relationships are declared in the inspected SQLAlchemy models:

- Lead → User (assigned_to, SET NULL); Lead → Client (client_id, SET NULL).
- CRMActivity → Lead (CASCADE); → Client (CASCADE); → User (actor_id, RESTRICT).
- User → Client (client_id, RESTRICT).
- Project → Client (RESTRICT); → Lead (SET NULL, unique); → User (owner_id, RESTRICT).
- ProjectTask → Project (CASCADE); → User (assignee_id, SET NULL).
- Quote → Client (RESTRICT); → Project (SET NULL); → User (created_by, RESTRICT).
- QuoteItem → Quote (CASCADE).
- Invoice → Client (RESTRICT); → Project (SET NULL); → Quote (SET NULL, unique); → User (created_by, RESTRICT).
- Payment → Invoice (RESTRICT); → User (recorded_by, RESTRICT).
- Contract → Project (RESTRICT); → Client (RESTRICT); → User (created_by, RESTRICT).
- WorkOrder → Project (CASCADE); → User (created_by, RESTRICT).
- PortalComment → Project (CASCADE); → User (author_id, RESTRICT).
- ProjectDocument → Project (CASCADE); → User (created_by, RESTRICT).
- DocumentVersion → ProjectDocument (CASCADE); → User (created_by, RESTRICT).
- DocumentAuditEvent → ProjectDocument (CASCADE); → DocumentVersion (SET NULL); → User (actor_id, RESTRICT).
- Notification → User (recipient_id, CASCADE).
- NotificationPreference → User (user_id, CASCADE, unique).
- NotificationVerificationChallenge → User (user_id, CASCADE).
- LoginAttempt, TelegramWebhookUpdate and VerificationEmailOutbox have no declared FK in their inspected model definitions.

**Implication:** a physical split that preserves these cross-service foreign keys is not a valid end state. Cross-domain references must become opaque IDs with application-level contracts; referential integrity and deletion behavior need explicit replacement policies.

## 4. Direct cross-domain access and transaction coupling

### CRM
- CRM routes directly load User to validate lead assignees and Client to validate lead/activity references.
- CRM owns lead/client/activity mutations, but currently shares the same DB session and transaction infrastructure as Identity and adjacent domains.
- Converting a won Lead into a Project is handled in the project route, which reads and updates Lead while creating Project. This is a direct CRM↔Project transaction boundary.

### Projects and workflow notifications
- Project routes directly load Client, User and Lead when creating or updating a project.
- On project status/owner changes, the route calls `project_recipient_ids`, which queries User by client_id, and `emit_workflow_notification`, which inserts Notification rows using the same caller AsyncSession and flushes before the project transaction commits.
- Therefore project state and notification enqueue are currently atomic in one database transaction. Extracting Notification without an outbox/event contract would change this behavior and could lose or duplicate notifications.

### Finance
- Finance route helper `_validate_client_project` directly loads Client and Project and verifies that the Project belongs to the selected Client.
- Quote creation persists Quote and QuoteItem in one transaction.
- Invoice creation locks an accepted Quote, checks client/currency/project/amount consistency, inserts Invoice and marks Quote converted in the same transaction.
- Payment recording locks Invoice, checks idempotency and outstanding balance, inserts Payment and updates Invoice status in the same transaction.
- These are finance-owned invariants. Finance should not rely on direct SQL access to CRM/Project databases after extraction; it needs trusted client/project validation contracts and stable snapshots/IDs.

### Documents
- Documents routes directly load Project to enforce developer ownership and client portal membership.
- Document creation and its audit event are flushed and committed together.
- Version-intent creation, version row and audit event are also committed together.
- The document aggregate (document, versions, audit events) is internally cohesive. Its external dependency is project authorization/access, which should be replaced by a Project access-check contract or signed claims with carefully defined revocation semantics.

### Identity and notifications
- Notification, preference and verification-challenge records all refer to User by FK.
- The notification worker needs user destination/verification data and preferences to deliver external messages.
- This means Notification extraction requires a stable identity/destination contract and a clear policy for user deletion, destination changes, consent changes and queued messages.

## 5. Coupling and extraction risk

| Boundary | Current coupling | Extraction risk | Required seam before split |
|---|---|---|---|
| CRM ↔ Projects | Won-lead conversion reads and updates Lead while creating Project | High | CRM command/API for lead conversion or event-driven project creation with idempotency and reconciliation |
| Projects ↔ Notifications | Same-session recipient lookup and notification insert | High | Transactional outbox in Project domain plus asynchronous notification consumer |
| Projects ↔ Documents | Document authorization directly reads Project | Medium | Project access-check API/contract; define cache and revocation behavior |
| CRM ↔ Finance | Finance validates Client directly | Medium | CRM client lookup/validation contract; define client snapshot semantics |
| Projects ↔ Finance | Finance validates Project/client relationship directly | High | Project ownership/association query contract; preserve financial snapshots |
| Identity ↔ all domains | Many FKs to User and direct User reads | High | Stable subject IDs, role/permission claims, account lifecycle and deletion contract |
| Notification ↔ Identity | User FK and worker reads destination/verification fields | High | Identity profile/destination contract and consent synchronization policy |

## 6. Candidate extraction sequence — revised recommendation

The Phase 43 sequence was a high-level proposal. Based on this model/route evidence, do **not** extract a service simply because its tables look separate.

1. **Foundation first:** define service identity, API conventions, tracing/correlation IDs, event envelope, idempotency, secrets, health/readiness and per-service migration policy. No production changes in this phase.
2. **Document domain as a possible first business extraction**, but only after the Project access contract is implemented and tested. Document/version/audit tables form a compact aggregate and the inspected document routes show limited external reads, although they still depend on Project and User authorization.
3. **Notification domain next or in parallel after an outbox seam:** the existing delivery worker/outbox/idempotency work is useful groundwork, but project notification enqueue currently shares the Project transaction and worker delivery depends on User fields. Introduce a transactional outbox and identity contract before separation.
4. **CRM and Project domains:** separate only after replacing the won-lead conversion cross-domain transaction with an explicit command/event workflow and reconciliation.
5. **Finance later:** retain its invoice/payment/quote invariants together. Finance has important cross-domain validation but its core financial transaction boundaries are internally cohesive; move it only after stable CRM and Project contracts exist.
6. **Identity boundary:** treat Identity as foundational, but do not split it early without first migrating all user references and defining account lifecycle semantics. It is a high-blast-radius dependency.

This is a recommended order for investigation and seam-building, not authorization to implement or deploy services.

## 7. Data ownership rules for target architecture

- One service is the sole writer for each owned aggregate and its tables.
- No cross-service SQL joins, direct table reads or foreign keys.
- Other services store opaque IDs and only the minimum denormalized snapshot needed for historical correctness.
- Commands that change another domain go through its API or an event-driven workflow; consumers must be idempotent.
- Use a transactional outbox in the producer's database for events that must correspond to committed state.
- Define event versioning, ordering expectations, retries, dead-letter handling and reconciliation before production use.
- Identity subject IDs are stable references; do not copy credentials or password hashes into other services.
- Financial documents preserve legally/accountingly relevant snapshots rather than dynamically depending on mutable CRM client fields.
- Cross-service deletion is a business workflow, not an implicit cascade.

## 8. Open questions and evidence limitations

- The inspected source proves declared model FKs and the route/service paths described above; it does not prove every runtime call path, background job, migration behavior or production data invariant.
- Contract and WorkOrder are grouped under Project delivery provisionally because their models are project-scoped. Product ownership and route coverage should be confirmed before final bounded-context approval.
- The audit did not inspect every route, every service helper, all migrations, every test or runtime query trace. This matrix is a focused architecture baseline, not a complete dynamic dependency proof.
- No PostgreSQL schema introspection, production data inspection, concurrency test or deployment was performed.
- Before any extraction, add contract tests for cross-domain access, transaction failure cases, duplicate event delivery and authorization revocation.

## 9. Phase 44 outcome

**Completed:** source-backed initial domain ownership matrix, declared FK graph, key direct cross-domain reads/writes, transaction coupling analysis and revised extraction recommendation.

**Not performed:** code refactor, service scaffolding, DB split, broker installation, migration execution, secrets change, PR merge, DNS or deployment.

**Next phase proposal (45):** define and test the first cross-domain seam: Project → Notification transactional outbox and consumer contract, while preserving atomic project updates. Before implementation, inspect existing workflow/event and notification tests and write acceptance criteria plus rollback plan.
