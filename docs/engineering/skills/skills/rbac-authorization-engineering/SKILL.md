---
name: rbac-authorization-engineering
version: 2.2
---
# RBAC and Authorization Engineering

## Purpose
Define authorization for roles, permissions, resources, organizations, and tenant boundaries.

## Responsibilities
- Own role/permission models, policy evaluation, resource checks, tenant scoping, and authorization tests.
- Coordinate authentication with identity engineering and memberships with organization-user engineering.

## Workflow
1. Inventory protected routes, resources, roles, permissions, and tenant boundaries.
2. Trace authorization from route through service to data query.
3. Build endpoint-to-policy and allow/deny test matrices.
4. Record gaps, abuse cases, and acceptance criteria.
5. Propose and implement only the smallest authorized change.
6. Run cross-tenant and privilege-boundary tests.
7. Report evidence, unresolved endpoints, and residual risk.

## Deliverables
- Role-permission-action-resource matrix and tenant ownership model.
- Endpoint coverage map, allow/deny test results, and privileged-action audit requirements.

## Safety
- Deny by default; never rely on frontend visibility as a security boundary.
- Never claim authorization coverage without server-side code and test evidence.
- No destructive production access tests without explicit authorization.
- Escalate cross-tenant exposure or privilege escalation immediately.

## Scope and ownership
Own role/permission models, policy evaluation, resource checks, tenant scoping, and authorization tests. Authentication is owned by identity engineering. UI visibility is never an authorization boundary.

## Repository inspection checklist
- Locate role, permission, membership, organization, ownership, policy, route guard, and service-layer checks.
- Trace protected routes through services to data queries; verify checks occur before reads and writes.
- Inspect default roles, permission seeding, role assignment, admin overrides, audit events, and cache/session propagation.
- Build endpoint-to-permission matrix and mark uncertain endpoints.

## Decision rules
- Deny by default.
- Enforce policies server-side at resource/action boundaries.
- Derive tenant scope from trusted membership, not arbitrary client-supplied IDs.
- Separate platform admin, tenant admin, and ordinary user privileges.
- Prefer narrow permissions over wildcard grants.
- Audit privileged changes and define role-change propagation.

## Threats and failure modes
Assess IDOR/BOLA, horizontal/vertical privilege escalation, tenant leakage, stale membership, confused deputy, and mass assignment.

## Required tests
User A cannot read/update/delete/export User B resources without permission; tenant A cannot access tenant B by changing path/query/body IDs; read does not imply write/delete/export; missing policy denies; revoked membership is enforced; privileged assignment is audited.

## Required deliverables
Role-permission-action-resource matrix; tenant ownership model; endpoint coverage map; allow/deny test matrix; privileged-action audit requirements.

## Acceptance criteria
All protected endpoints mapped to explicit policy; cross-tenant read and mutation tests; default deny; membership/role propagation documented; no frontend-only authorization claims.

## Stop and escalation
Escalate cross-tenant access, privilege escalation, unaudited superuser action, or bypass. No destructive production access tests without approval.

## Evidence format
Finding ID, severity, actor, action, resource, tenant context, path/symbol, test result, impact, remediation, status.
