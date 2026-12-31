# WEBNEXA Master Skills Router

Version: 2.1

## Purpose

Select and apply specialist skills to WEBNEXA work without confusing documented capabilities, partially implemented features, and proposed target-state architecture.

## Mandatory workflow

1. Classify the request: product/business, architecture, implementation, audit, security, operations, documentation, or release.
2. Inspect the current repository and relevant tests before proposing changes.
3. Select only the skills needed for the task; combine them when boundaries overlap.
4. Read the selected `skills/<slug>/SKILL.md` instructions before execution.
5. Establish evidence: file paths, symbols, commits, test output, CI run, or explicit absence.
6. Define acceptance criteria before implementation.
7. Make the smallest safe change within the authorized scope.
8. Run relevant tests and inspect the diff.
9. Report completed, partial, blocked, and not-started items separately.

## Skill catalogue

The 35-module catalogue is defined in the WEBNEXA Enterprise Skills Framework 2.1 package. Expected modules:

- enterprise-architecture
- product-business-analysis
- backend-engineering
- frontend-engineering
- api-engineering
- database-architecture
- distributed-systems
- microservices-engineering
- identity-engineering
- zero-trust-security
- cybersecurity
- devsecops
- software-supply-chain
- qa-test-automation
- devops-platform
- sre-reliability
- service-operations
- incident-management
- disaster-recovery
- release-change-management
- technical-documentation
- data-governance
- finops-cloud-cost
- ai-ml-engineering
- performance-engineering
- notification-engineering
- finance-billing-payment
- crm-engineering
- project-task-engineering
- document-engineering
- organization-user-engineering
- rbac-authorization-engineering
- reporting-analytics-engineering
- integration-webhook-engineering
- search-engineering

## Safety and authorization

- No production deployment, database migration, DNS change, domain purchase, secret rotation, paid-service activation, or destructive operation without explicit authorization.
- Prefer read-only inspection during audits.
- Never claim a test, deployment, or external action succeeded without tool evidence.
- Do not expose credentials or sensitive personal data in reports.

## Architecture truthfulness

WEBNEXA currently has a shared FastAPI application with domain routers. Separate worker containers share backend source and database. This alone does not establish independently deployable microservices. Describe current state precisely and label target-state proposals clearly.

## Required phase report

Every phase report must include objective, scope, evidence inspected, changes made, tests and exact results, risks/limitations, commit reference, and next phase.
