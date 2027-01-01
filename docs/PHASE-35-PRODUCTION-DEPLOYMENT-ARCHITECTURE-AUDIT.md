# WEBNEXA — Production Deployment & Architecture Audit (Phase 35)

Date: 2027-01-01
Branch reviewed: `main`
Scope: repository deployment configuration, runtime topology, backend settings, notification worker, frontend lead proxy, Alembic metadata and CI workflow.
Mode: read-only review. No production server or database changes were made.

## Executive summary

The application was successfully started on the Webdock VPS using the deployment snapshot at commit `ecfef097de01eae3c018a5d17c494234af19326e` (as reported during deployment). The user supplied terminal evidence showed:
- PostgreSQL container healthy.
- Alembic current revision `0016_login_attempt_throttling`.
- FastAPI responding with HTTP 200 from inside the Docker network.
- Next.js responding with HTTP 200 on the host loopback.
- The then-deployed notification worker logged startup and had `RestartCount=0`.

This confirms a running application baseline, not full production readiness. DNS, public HTTPS, end-to-end lead submission, outbound provider delivery, backups, monitoring, and security acceptance remain unverified.

## Important repository/server drift

The current `main` branch Compose file now defines:
- `api`, `web`, `db`
- `notification-delivery-worker`
- `project-event-worker`
- `verification-email-worker`
- Docker file-backed secrets under `./secrets` (or `WEBNEXA_SECRETS_DIR`).

The VPS deployment evidence predates this topology and showed the older service names `api`, `db`, `web`, `worker`, with the worker command `python -m app.services.notification_worker`. The server's existing `.env` was created for the earlier Compose definition and does not prove that the newer file-backed secret files exist.

**Do not run `git pull` followed by `docker compose up` against the live VPS until the secret files, new worker modules, environment mapping, and migration compatibility have been checked.** A Compose update may fail to start services or leave the application partially unavailable.

## Findings

### P0 — Deployment configuration drift (release blocker)
Evidence: current `docker-compose.yml` has three dedicated worker services and file-backed secrets, while VPS screenshots show the older single worker service and plain `.env`-based deployment.
Risk: accidental update can fail due to missing secret files or changed service/module topology.
Required action: prepare a versioned deployment migration plan; verify every secret file and worker entrypoint; run `docker compose config -q` and image builds before applying; retain rollback image/commit and database backup.

### P1 — Worker health checks need implementation verification
Current Compose health checks depend on `/tmp/webnexa-worker-health` being refreshed within 180 seconds. The inspected `backend/app/services/notification_worker.py` does not itself show a heartbeat-file update. Dedicated worker modules must be checked for heartbeat implementation before relying on those health checks.
Risk: a healthy worker may be reported unhealthy, or a stale heartbeat may mask a stopped loop if lifecycle handling is incorrect.
Required action: verify each worker writes and refreshes a heartbeat only after a successful loop iteration; test stale heartbeat and graceful shutdown.

### P1 — Outbound integrations are not proven operational
Current configuration has SMTP and Telegram secrets, but the deployed environment has no evidence of verified provider credentials, confirmed destinations, or successful delivery.
Risk: queued notifications can retry or dead-letter; users may assume email/Telegram delivery is active when it is not.
Required action: keep provider delivery disabled until credentials, consent, verified destination, TLS, retry/dead-letter monitoring, and a controlled test delivery are confirmed.

### P1 — Public lead intake needs abuse protection and end-to-end validation
The Next.js lead proxy validates JSON, content type, size, required fields, consent, locale, and honeypot. No distributed rate limiter or CAPTCHA/bot challenge is visible in the inspected route.
Risk: public endpoint abuse, spam, and database load.
Required action: add edge/application rate limiting, request/IP abuse telemetry with trusted-proxy handling, and test valid/invalid lead submission from browser through API into PostgreSQL.

### P1 — Database backup and restore are not demonstrated
Compose uses a named PostgreSQL volume, but a volume is not a backup.
Risk: loss of customer, project, invoice, and payment data after disk/provider failure or operator error.
Required action: configure encrypted off-server backups, retention, access restrictions, and a documented restore drill before accepting real customer data.

### P1 — Monitoring and operational alerting are not demonstrated
Container status and logs have been manually inspected, but no external uptime monitor, structured request correlation, worker queue metrics, disk alerts, or notification on service failure has been demonstrated.
Required action: add health endpoints/checks, log rotation, resource thresholds, alerting, and an operational runbook.

### P2 — Finance scope must be represented accurately
Existing finance modules include quotes, invoices, and manual payment records. They should not be represented as a statutory accounting ledger or fully integrated payment processing without additional implementation and validation.
Required action: label the current scope accurately and define statutory accounting/payment gateway requirements separately.

### P2 — Document management remains limited
The existing document model/version metadata does not by itself prove secure file-byte storage, malware scanning, signed download URLs, or retention controls.
Required action: implement and audit object storage, upload validation, malware scanning, authorization, encryption, and deletion/retention workflows before storing sensitive documents.

### P2 — CI does not cover all deployment-critical changes
The inspected CI path filters include source/backend and selected root config files, but do not include `docker-compose.yml`, Dockerfiles, `.dockerignore`, or deployment scripts.
Risk: deployment changes can bypass CI.
Required action: include all deployment files in path filters and add Compose config/build checks, container smoke tests, and security/dependency scanning.

## Current verified baseline

| Item | Evidence | Status |
|---|---|---|
| VPS OS | Ubuntu 24.04.5 LTS screenshot | Verified |
| Docker daemon | systemd active | Verified |
| PostgreSQL | Compose reported healthy | Verified at time of screenshot |
| Alembic | revision 0016 at head | Verified at time of screenshot |
| FastAPI | in-network HTTP 200 | Verified |
| Next.js | host-loopback HTTP 200 | Verified |
| Notification worker | startup log, running, RestartCount 0 | Verified at time of screenshot |
| Public DNS / HTTPS | not supplied | Not verified |
| Lead E2E | not executed | Not verified |
| SMTP / Telegram delivery | no provider success evidence | Not verified |
| Backups / restore | no evidence | Not verified |
| Current main Compose on VPS | not verified; known drift | Not verified |

## Safe next sequence

1. Freeze current VPS deployment at its known commit; do not pull new main yet.
2. Capture current server commit, Compose service list, running container image IDs, and sanitized environment key names (never print values).
3. Back up PostgreSQL and test backup integrity.
4. Compare the VPS Compose and repository main Compose.
5. Verify new worker modules and secret-file contract.
6. Extend CI to validate Docker/Compose changes.
7. Deploy a reviewed, pinned commit with rollback procedure.
8. Configure Nginx, DNS and TLS only after confirming the intended domain and DNS target.
9. Perform browser-to-database lead E2E and controlled health tests.
10. Only then assess limited production acceptance.

## Conclusion

WEBNEXA is running on the VPS in a baseline configuration, but it is not yet certified production-ready. The most urgent next task is reconciling the current GitHub `main` deployment topology with the older running VPS topology without losing the working service or database.
