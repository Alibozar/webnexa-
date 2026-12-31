# Repository Capability Register

Baseline branch: `fix/audit-remediation-2026-12`  
Baseline commit: `1aa64890067d19e3cb3573ad2bf676924f73c1dd`

| Domain | Evidence-based status | Notes |
|---|---|---|
| Backend API | Implemented | Shared FastAPI application mounts domain routers. |
| Authentication | Implemented, further audit required | Password hashing and JWT security code exist. |
| Authorization/RBAC | Partial | Shared-app permission code exists; full policy coverage requires audit. |
| CRM | Partial | CRM domain routes/models exist; acceptance and lifecycle coverage require validation. |
| Projects/tasks | Partial | Project domain and event dispatch exist; end-to-end acceptance remains to be verified. |
| Billing | Partial | Quote, invoice, and payment records exist. |
| External payment gateway | Not evidenced | Do not claim live gateway processing. |
| Documents | Partial | Metadata, versions, and audit events exist. |
| Production object storage | Not evidenced | README identifies this as outstanding. |
| Notifications | Partial | Delivery worker and durable attempts exist; ambiguous outcomes need reconciliation. |
| Independent microservices | Not evidenced | Workers share backend source and database; not sufficient to prove independent services. |
| Privacy/legal approval | Outstanding | Production review and retention/deletion controls remain acceptance gates. |
| Operations/observability | Partial/outstanding | Production worker supervision, alerting, and runtime verification remain. |
| Abuse protection | Outstanding | Production abuse rate limits remain to be completed. |

## Evidence policy

Update this register only after inspecting repository code, configuration, tests, or operational evidence. Use `Implemented`, `Partial`, `Not evidenced`, and `Outstanding` carefully; absence of evidence is not proof of absence.
