# WEBNEXA DevOps and CI/CD Architecture
**Document ID:** DEVOPS-ARCH-001  
**Status:** Proposed deployment baseline based on repository inspection  
**Repository:** Alibozar/webnexa-  
**Branch:** fix/audit-remediation-2026-12

## 1. Purpose

Define a secure, repeatable build, test, release, deployment, monitoring, backup, and rollback approach for WEBNEXA. This is an architecture document only. It does not deploy the application or create CI workflows.

## 2. Current repository evidence

Inspected branch files:
- Root `Dockerfile`: multi-stage Node 22 image; installs frontend dependencies using `npm install`, builds Next.js, and runs as a non-root `nextjs` user.
- `backend/Dockerfile`: Python 3.12 slim image, installs `backend/requirements.txt`, copies source, and starts Uvicorn. It does not currently define a non-root runtime user.
- `docker-compose.yml`: defines PostgreSQL 16, API, notification worker, and web services on an internal network; PostgreSQL data uses a named volume; database healthcheck is configured; API migrations run in the API startup command; frontend port is bound to localhost.
- `backend/.env.example`: documents JWT, login-throttle, SMTP, Telegram, and notification worker settings.
- `README.md`: states production database, payment gateway, messaging accounts, and object storage are not connected; worker supervision/alerts and comprehensive automated tests remain outstanding; no deployment or production service connection should occur without separate approval.
- `next.config.ts`: disables the powered-by header and enables React strict mode.

The inspected paths did not include `.github/workflows/ci.yml` or `.github/workflows/deploy.yml`. This limited check does not prove there are no workflows under other names or directories.

## 3. Target environment model

Maintain separate environments:
- Local: developer machines, synthetic data, local Compose.
- CI: ephemeral test environment, no production credentials or personal data.
- Staging: production-like configuration and isolated data; deployment requires authorized approval.
- Production: restricted access, monitored, backed up, and deployed only through an approved release process.

Use separate databases, secrets, domains, storage buckets, and third-party credentials per environment. Never copy production secrets into local or CI environments.

## 4. Container build standards

### 4.1 Frontend
- Keep the existing multi-stage build and non-root runtime.
- Use a committed lockfile and deterministic `npm ci` rather than `npm install` in CI/container builds.
- Consider Next.js standalone output to reduce runtime image contents after validating static assets and runtime requirements.
- Pin base images by supported version and, for controlled production releases, digest.
- Add image scanning and provenance/SBOM generation.

### 4.2 Backend
- Add a dedicated non-root runtime user and ensure application files have minimal required permissions.
- Use deterministic dependency installation from a committed lockfile or fully pinned dependency strategy.
- Separate build-time and runtime packages; avoid retaining compilers/build tools in the runtime image.
- Add container health checks or orchestrator health probes for readiness and liveness.
- Run with least privilege, read-only root filesystem where practical, dropped Linux capabilities, and resource limits.

### 4.3 Compose and orchestration
- Keep PostgreSQL, API, worker, and web on private networks; expose only the reverse proxy/web entry point publicly.
- Do not publish database or API ports to the public interface.
- Add readiness/health checks for API, worker, and web, not only PostgreSQL.
- Use restart policies with monitoring; restart policy is not a substitute for alerting.
- Use persistent storage for database and object storage only; treat containers as replaceable.
- Review Compose interpolation of database credentials. Passwords containing reserved URL characters can break a constructed DATABASE_URL; use safe URL encoding or a secret/config mechanism that avoids ambiguous string interpolation.
- Do not use mutable tags alone for production image identity; deploy immutable image digests.

## 5. Configuration and secrets

- Keep `.env` out of Git and restrict file permissions on servers.
- Use a secrets manager or protected deployment secrets for production.
- Generate distinct high-entropy secrets for JWT, login throttling, Telegram webhook, SMTP, database, and other integrations.
- Never print secrets in CI logs or pass them as build arguments that may be persisted in image metadata/layers.
- Rotate credentials on staff changes, suspected exposure, and according to an approved schedule.
- Validate required production variables at startup and fail closed when critical secrets are missing.
- Use separate least-privilege database credentials for migrations, API runtime, and backup jobs where operationally feasible.

## 6. Database migrations and release ordering

Current Compose starts the API with `alembic upgrade head && uvicorn ...`. This couples migration execution to API startup.

Target release process:
1. Build and scan immutable images.
2. Run tests and migration validation in CI.
3. Take a verified pre-release backup when the migration risk requires it.
4. Run migrations once as a controlled release job, not concurrently in every API replica.
5. Confirm migration success.
6. Deploy the API and worker image.
7. Deploy the frontend image.
8. Run smoke tests and verify metrics/logs.
9. Keep rollback instructions and compatible schema strategy available.

Prefer backward-compatible expand/contract migrations. Do not assume database downgrades are safe; forward-fix or restore may be required. Test migrations against a disposable copy of the supported PostgreSQL version.

## 7. CI pipeline

Recommended pull-request stages:
1. Checkout and dependency caching with lockfile integrity.
2. Frontend lint and TypeScript checks.
3. Frontend production build.
4. Backend lint/type checks once the project selects and configures those tools.
5. Backend unit and integration tests against isolated PostgreSQL.
6. Migration upgrade validation.
7. Security/dependency and secret scanning.
8. Docker build for frontend and backend.
9. Container image scan and SBOM publication.
10. Publish test reports and immutable artifacts.

A failed required stage must block merge. CI should use least-privilege GitHub permissions and must not have production deployment credentials for ordinary pull requests.

## 8. CD and deployment approval

- Build once and promote the same immutable artifact from staging to production.
- Deploy only from a protected branch/tag and after required reviews and CI checks.
- Use environment protection rules and manual approval for production.
- Prefer rolling or blue/green deployment after health/readiness checks are reliable.
- Run post-deploy smoke tests for public pages, API health, login, lead intake, and critical authorized workflows.
- Automatically stop rollout on failed health checks; rollback to the last known-good image where schema compatibility permits.
- No automatic domain purchase, DNS changes, production deployment, or live data migration without explicit owner approval.

## 9. Reverse proxy and network

- Terminate TLS at a maintained reverse proxy/load balancer.
- Redirect HTTP to HTTPS and enable HSTS only after HTTPS is consistently available.
- Forward only required headers and configure trusted proxy behavior explicitly.
- Restrict direct access to internal API and database services.
- Configure request body size, timeouts, rate limits, and upstream health checks.
- Keep administrative endpoints private or behind strong authentication and network restrictions.

## 10. Observability and operations

Collect:
- Structured application logs with request/correlation IDs and secret/PII redaction.
- Metrics for request rate, error rate, latency, saturation, database pool, worker queue age, and job failures.
- Traces across gateway/API/service boundaries when service extraction begins.
- Alerts for repeated 5xx, failed health checks, database capacity, disk pressure, backup failure, worker backlog, and certificate expiry.

Define on-call ownership, alert severity, response playbooks, and maintenance windows. Monitoring products and SLO thresholds remain open decisions.

## 11. Backup and recovery

- Schedule encrypted PostgreSQL backups and verify completion.
- Define point-in-time recovery/WAL retention where the selected PostgreSQL hosting model supports it.
- Back up uploaded objects separately once production object storage is integrated.
- Store backups outside the primary failure domain with restricted credentials.
- Perform regular restore drills into an isolated environment and record recovery duration and data-loss window.
- Set RPO, RTO, retention, and geographic requirements with the owner; do not infer values.
- A Docker named volume alone is not a backup.

## 12. Deployment checklist

Before each production release:
- [ ] PR approved and required CI checks green.
- [ ] Images built, scanned, and identified by immutable digest.
- [ ] Environment variables and secrets verified without exposing values.
- [ ] Migration reviewed and tested against supported PostgreSQL.
- [ ] Backup status and restore readiness checked.
- [ ] Staging smoke and regression tests passed.
- [ ] Production approval recorded.
- [ ] Deployment and post-deployment smoke tests completed.
- [ ] Metrics/logs checked and rollback path available.

## 13. Open decisions

- Production host/orchestrator and reverse proxy.
- Registry and image retention policy.
- GitHub Actions runner and environment protection configuration.
- Secrets manager.
- Monitoring/logging/tracing stack.
- Backup provider, retention, RPO, and RTO.
- Deployment strategy and maintenance window.
- DNS/TLS ownership and production domain.
- Whether staging is hosted on the same VPS or a separate environment.

## 14. Implementation boundary

This commit adds documentation only. It does not add CI/CD workflows, modify Dockerfiles/Compose, provision infrastructure, configure DNS/TLS, create secrets, run migrations, or deploy to the Webdock VPS. All production actions remain subject to explicit approval.
