---
name: cybersecurity
version: 2.2
---
# Cybersecurity Engineering

## Purpose
Provide evidence-based security assessment, threat modeling, vulnerability triage, and remediation verification.

## Responsibilities
- Own security review coordination, threat models, vulnerability findings, mitigation validation, and residual-risk reporting.
- Coordinate specialist reviews with identity, RBAC, DevSecOps, supply-chain, data-governance, and SRE skills.

## Workflow
1. Inventory assets, data classes, trust boundaries, and entry points.
2. Inspect security-sensitive code, configuration, dependencies, and tests.
3. Build threat and abuse-case models.
4. Triage findings by evidence, severity, exploitability, and impact.
5. Propose and implement authorized remediation.
6. Verify fixes with regression tests or reproducible evidence.
7. Report residual risk and limitations.

## Deliverables
- Asset/trust-boundary inventory and threat model.
- Findings register with severity, confidence, evidence, impact, remediation, and owner.
- Remediation verification and residual-risk register.

## Safety
- Protect credentials and personal data in reports.
- Do not conduct destructive or intrusive production testing without explicit authorization.
- Escalate suspected active exploitation, credential compromise, cross-tenant exposure, RCE, or sensitive-data disclosure.
- Never claim a system is secure based only on documentation or scanner output.

## Scope and ownership
Own security review coordination, threat models, findings, mitigation validation, and residual-risk reporting. Use identity, RBAC, DevSecOps, supply-chain, data-governance, and SRE specialists as needed.

## Repository inspection checklist
- Inventory assets, data classes, trust boundaries, entry points, dependencies, privileged operations, and data flows.
- Inspect authentication, authorization, validation, serialization, file handling, secrets, logging, network configuration, dependencies, CI, and deployment manifests.
- Review security tests and configuration. Do not infer runtime controls from documentation alone.
- Map findings to exact paths/symbols and reachable attack surfaces.

## Threat-model method
For each boundary record assets, actors, entry points, trust assumptions, abuse cases, existing controls, likelihood, impact, and residual risk. Consider spoofing, tampering, repudiation, information disclosure, denial of service, and privilege escalation.

## Decision rules
Prioritize confirmed reachable vulnerabilities by exploitability, exposure, and business/data impact. Distinguish confirmed vulnerability, suspected weakness, hardening recommendation, and absence of evidence. Verify fixes with regression tests or reproducible evidence.

## Threats and failure modes
Assess unauthorized access, malformed input, injection boundaries, unsafe uploads, secret leakage, excessive request rates, insecure defaults, vulnerable dependencies, and tenant boundary failures. Do not conduct destructive production testing without approval.

## Required deliverables
Asset/trust-boundary inventory; threat model; findings register with severity/confidence/evidence/impact/remediation/owner; remediation verification; residual-risk register.

## Acceptance criteria
High-risk assets and entry points inventoried; high-severity findings have evidence or stated uncertainty; fixes have verification; open risks have owners; repository review is not misrepresented as runtime penetration testing.

## Stop and escalation
Immediately escalate suspected active exploitation, credential compromise, cross-tenant exposure, RCE, or sensitive-data disclosure. Preserve evidence and avoid destructive changes.

## Evidence format
Finding ID, severity, confidence, asset, actor, attack path, path/symbol, reproduction, impact, control, test evidence, owner role, residual risk.
