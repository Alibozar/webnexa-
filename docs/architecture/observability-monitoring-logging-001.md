# WEBNEXA Monitoring, Logging and Observability Architecture
**Document ID:** OBS-ARCH-001  
**Status:** Proposed operational baseline based on repository inspection  
**Repository:** Alibozar/webnexa-  
**Branch:** fix/audit-remediation-2026-12

## 1. Purpose

Define how WEBNEXA will expose operational health, diagnose failures, measure user-facing performance, monitor asynchronous notification delivery, and alert operators. This is a design document; it does not install a monitoring stack or configure production alerts.

## 2. Current-state evidence

Inspected branch source:
- `backend/app/main.py` creates a FastAPI application, registers routers, and configures CORS. API docs are disabled when `APP_ENV=production`.
- `backend/app/core/config.py` provides a `LOG_LEVEL` setting and worker polling/batch settings.
- `backend/app/services/notification_worker.py` uses a named Python logger, logs worker startup, batch completion, and unexpected exceptions. It does not expose a metrics endpoint in the inspected file.
- `docker-compose.yml` includes a PostgreSQL healthcheck. API, worker, and web do not show dedicated healthchecks in the inspected Compose file.
- `README.md` explicitly lists production worker supervision, alerts, and operator audit trail as outstanding.

No centralized metrics, tracing, log aggregation, alert manager, or operational dashboard was evidenced by this inspection. This is a source-level observation, not a live-server check.

## 3. Observability objectives

1. Detect outages and degradation before customers report them.
2. Correlate a user request across frontend, API, database, and background worker.
3. Measure latency, traffic, errors, and resource saturation.
4. Detect stuck or repeatedly failing notification jobs.
5. Preserve security-relevant audit events without logging secrets or unnecessary personal data.
6. Provide actionable alerts with an owner and runbook.

## 4. Target architecture

### 4.1 Signals
Collect three complementary signal types:
- **Metrics:** numeric time series for request volume, latency, error rates, resource use, DB pools, and worker queues.
- **Logs:** structured event records with severity and correlation identifiers.
- **Traces:** request spans across frontend/API/database and, when extracted, service-to-service calls.

Use OpenTelemetry-compatible instrumentation where practical so exporters and vendors can change without rewriting business logic.

### 4.2 Logical pipeline
Application and infrastructure instrumentation → telemetry collector/agent → metrics, log, and trace backends → dashboards and alert rules → notification channel/on-call owner.

Keep telemetry endpoints and dashboards private. Use authenticated access, TLS, least privilege, and separate retention policies.

## 5. Request correlation

- Accept or generate a request ID at the trusted edge.
- Validate and normalize externally supplied correlation IDs; do not allow arbitrary unbounded values.
- Propagate the ID through Next.js API routes, FastAPI request context, database operations where useful, and outbound provider calls.
- Include request ID, trace ID, service name, environment, and release version in structured logs.
- Return a safe request/correlation ID in error responses so support can locate the event.
- Never use user-supplied IDs as metric labels; high-cardinality labels can exhaust monitoring storage.

## 6. Logging standard

### 6.1 Structured fields
Recommended fields:
- `timestamp` (UTC), `severity`, `service`, `environment`, `version`
- `message`, `request_id`, `trace_id`, `span_id`
- `route_template`, `method`, `status_code`, `duration_ms`
- `actor_id` only where operationally necessary and access-controlled
- `event_name`, `outcome`, and a stable error code

### 6.2 Redaction
Never log:
- Passwords, password hashes, JWTs, refresh tokens, authorization headers, API keys, webhook secrets, SMTP credentials, verification tokens, or database connection strings.
- Full payment credentials or unnecessary personal data.
- Full document contents or sensitive request bodies.

Use allowlisted fields rather than logging arbitrary request payloads. Define retention and access rules for logs. Separate security audit events from ordinary debug logs where stronger integrity and retention are required.

### 6.3 Severity
- DEBUG: local diagnostics only; disabled or tightly controlled in production.
- INFO: lifecycle and successful operational events.
- WARNING: recoverable anomalies, throttling, retries, and degraded dependencies.
- ERROR: failed requests/jobs and unexpected exceptions.
- CRITICAL: service-wide outage, data integrity incident, or severe security event.

## 7. Metrics

### 7.1 Frontend and edge
- Request count and status distribution.
- Page/API latency percentiles (p50, p95, p99).
- Availability and TLS/certificate expiry.
- Frontend build/release identifier and client-side error rate, collected with privacy-safe aggregation.

### 7.2 FastAPI
- Request count by route template, method, and status class.
- Request duration histogram.
- In-flight requests and process health.
- Authentication failures, throttling events, and authorization denials as aggregate counters.
- Dependency/DB operation latency and error counts.

### 7.3 PostgreSQL
- Connection count and pool utilization.
- Query latency, slow queries, transaction failures, locks, deadlocks, and replication/backup status where applicable.
- CPU, memory, disk capacity, I/O, and connection saturation.

### 7.4 Notification worker
- Queue depth by channel/status.
- Oldest queued job age.
- Jobs processed, delivered, retried, permanently failed, and skipped.
- Provider latency and error class.
- Worker heartbeat/last successful batch timestamp.
- Retry age and dead-letter/manual-review backlog if such a state is implemented.

Do not label metrics with user IDs, email addresses, project IDs, raw URLs, or other high-cardinality/personal values.

## 8. Health and readiness

Define distinct endpoints or probes:
- **Liveness:** process is running and event loop responds; should not fail merely because a downstream dependency is temporarily unavailable.
- **Readiness:** instance can safely receive traffic; may check database connectivity and required configuration.
- **Dependency status:** internal operational view of database/provider/worker health, protected from public access.

Add Compose or orchestrator healthchecks for API, web, and worker. A worker health signal should prove that its loop is progressing, not merely that the process exists. Avoid expensive deep checks on every load-balancer probe.

## 9. Distributed tracing

- Instrument inbound HTTP requests and outbound HTTP/database calls.
- Propagate W3C Trace Context across trusted internal boundaries.
- Add spans for notification claim/delivery, finance operations, document metadata actions, and lead submission.
- Exclude secrets and sensitive payloads from span attributes.
- Sample normal traffic at a controlled rate; retain error and high-latency traces at a higher rate where supported.
- Add service identity and deployment version attributes after services are split.

## 10. Alert strategy

Initial alert candidates:
- Public endpoint availability failure.
- Sustained 5xx increase or p95/p99 latency degradation.
- API or worker readiness failure.
- Database connection exhaustion, disk nearing capacity, deadlocks, or backup failure.
- Notification queue age/depth growing continuously; repeated provider failures.
- Elevated login throttling or authorization-denial anomalies.
- Certificate nearing expiry.
- Sudden error increase after a deployment.

Each alert must include severity, affected service, environment, first-seen time, dashboard link, runbook link, and owner. Group duplicate alerts and use inhibition to avoid alert storms. Thresholds and evaluation windows must be set from measured baselines and agreed SLOs, not guessed.

## 11. Dashboards

Recommended dashboards:
1. Executive service health: availability, latency, error rate, release version.
2. API operations: route latency, status codes, request volume, dependency failures.
3. Database: connections, query latency, locks, disk, backup health.
4. Worker: queue age/depth, delivery outcomes, retries, provider failures.
5. Security: login failures, throttling, authorization denials, webhook failures.
6. Infrastructure: CPU, memory, disk, network, container restarts.

Keep dashboards role-restricted and avoid personal or confidential data in panels.

## 12. Incident response and runbooks

Create runbooks for:
- API/web outage.
- Database unavailable or saturated.
- Failed migration or bad release.
- Notification worker stopped or queue backlog.
- Email/Telegram provider outage.
- Disk exhaustion and backup failure.
- Suspected credential leak or unauthorized access.

Each runbook should state detection signals, impact assessment, safe diagnostic commands, escalation owner, mitigation, recovery validation, and post-incident review requirements. Do not run destructive recovery actions without approval and a verified backup.

## 13. Retention and privacy

- Define separate retention for metrics, traces, application logs, and security audit events.
- Minimize personal data and restrict access to identifiable records.
- Document lawful purpose and access controls for telemetry.
- Redact or pseudonymize identifiers where possible.
- Ensure telemetry storage location and cross-border processing are reviewed against applicable legal/privacy requirements before production use.

## 14. Implementation roadmap

1. Add request/correlation ID middleware and structured logging with redaction.
2. Add API/web/worker liveness and readiness checks.
3. Instrument API and worker metrics.
4. Add PostgreSQL and host/container monitoring.
5. Deploy private telemetry collector and backends.
6. Build dashboards and baseline SLOs.
7. Add actionable alerts and runbooks.
8. Add distributed tracing and service-level telemetry as microservices are extracted.
9. Test alert delivery and incident exercises.

## 15. Open decisions

- Monitoring vendor/stack and hosting location.
- Metrics/logs/traces retention periods.
- SLO targets and alert thresholds.
- On-call ownership and notification channels.
- Privacy review and telemetry data residency.
- Whether monitoring is hosted on the VPS or external managed service.

## 16. Implementation boundary

This commit adds documentation only. It does not add instrumentation, health endpoints, dashboards, collectors, alert rules, log storage, tracing, or server configuration. No production server was accessed or changed.
