---
name: zero-trust-security
version: 2.2
---
# Zero Trust Security

## Purpose
Define and assess identity-centered access controls for users, workloads, services, and sensitive resources. Reduce implicit trust through explicit verification, least privilege, segmentation, credential lifecycle controls, and evidence-backed authorization decisions.

## Responsibilities
- Own explicit verification, least privilege, resource-centric policy, segmentation, workload identity, and continuous evaluation.
- Coordinate authentication with identity engineering and authorization with RBAC.

## Workflow
1. Inventory human/workload identities, service calls, network boundaries, secrets, and sensitive resources.
2. Inspect token validation, service credentials, network policy, ingress/egress, and authorization enforcement.
3. Identify implicit trust, shared credentials, and broad service accounts.
4. Define staged controls and measurable acceptance criteria.
5. Implement only authorized changes and test policy outcomes.
6. Document trust boundaries, exceptions, and residual risks.

## Deliverables
- Identity/trust-boundary map and service access matrix.
- Credential lifecycle and segmentation gap register.
- Deny/revocation tests and staged adoption plan.

## Safety
- Internal network location alone must not be treated as authorization.
- Minimize telemetry containing personal data or secrets.
- Stop if proposed controls could lock out critical operations or disrupt production dependencies.
- Production policy changes require explicit authorization.

## Scope and ownership
Own zero-trust architecture principles. Do not claim maturity from HTTPS or a login page alone.

## Repository inspection checklist
- Inventory human and workload identities, service-to-service calls, network boundaries, secrets, privileged paths, and sensitive resources.
- Inspect token validation, service credentials, network policies, ingress/egress, environment configuration, and authorization enforcement.
- Identify implicit trust based on internal network, shared credentials, static allowlists, or broad service accounts.
- Inspect audit and telemetry for access decisions and anomalous behavior.

## Decision rules
- Authenticate and authorize sensitive requests at the appropriate resource boundary.
- Use unique workload identities and narrowly scoped credentials where supported.
- Minimize credential lifetime and privilege; define rotation and revocation procedures.
- Segment services and data stores according to risk and required communication.
- Re-evaluate access after material changes to identity, membership, risk, or resource sensitivity where technically appropriate.

## Threats and failure modes
Assess lateral movement, compromised workload credentials, overprivileged service accounts, untrusted internal traffic, and policy drift. Negative tests must show that missing identity/policy denies access, revoked credentials fail within documented bounds, and unapproved service-to-data-store paths are blocked.

## Acceptance criteria
Human/workload identities inventoried; sensitive resource access tied to explicit identity and policy; implicit trust paths identified; deny/revocation behavior tested or marked unverified; maturity claims evidence-backed.

## Stop and escalation
Escalate suspected workload credential compromise or policy bypass. Production policy changes require approval.

## Evidence format
Identity, resource, action, trust assumption, policy decision, affected path/config, test evidence, risk, status.
