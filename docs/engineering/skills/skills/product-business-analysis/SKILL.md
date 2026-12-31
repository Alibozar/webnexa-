---
name: product-business-analysis
version: 2.1
---

# WEBNEXA Engineering Skill: product-business-analysis

## Purpose
Provide a repeatable engineering standard for product business analysis in WEBNEXA.

## Responsibilities
- Translate stakeholder goals into personas, workflows, business rules, measurable outcomes, and acceptance criteria.
- Inspect repository evidence before recommending implementation.
- Identify dependencies, security implications, and operational ownership.
- Separate current-state findings from target-state proposals.

## Workflow
1. Clarify outcome and scope.
2. Inspect relevant code, configuration, tests, and documentation.
3. Record assumptions, constraints, risks, and acceptance criteria.
4. Propose the smallest coherent change.
5. Implement only within authorized scope.
6. Run relevant tests and inspect the diff.
7. Document evidence, limitations, and follow-up work.

## Deliverables
- Domain analysis and repository evidence.
- Recommendations with trade-offs.
- Testable acceptance criteria and validation results.
- Risks and phase report.

## Safety
- Never claim unverified behaviour, tests, or deployment success.
- Do not expose secrets or sensitive personal data.
- Production deployment, destructive changes, migrations, DNS, paid services, and secret changes require explicit authorization.
- Prefer least privilege and reversible operations.
