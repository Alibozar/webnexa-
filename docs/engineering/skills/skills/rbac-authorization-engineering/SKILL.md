---
name: rbac-authorization-engineering
version: 2.2
---
# RBAC and Authorization Engineering

## Purpose
Define authorization for roles, permissions, resources, organizations, and tenant boundaries.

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
