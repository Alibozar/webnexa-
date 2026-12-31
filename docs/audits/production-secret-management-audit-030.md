# WEBNEXA — Production Secret Management Audit (Phase 30)

**Branch:** `fix/audit-remediation-2026-12`  
**Scope:** Repository configuration review only. No production host, secret values, or running containers were accessed.

## Executive result

**Status: PARTIAL / NOT PRODUCTION-READY.** The current Compose configuration passes the complete root `.env` file to both the API and worker containers. It also interpolates the PostgreSQL password into `DATABASE_URL`, exposing the credential in the container environment. The repository does not yet implement a complete Docker Secrets or external secret-manager workflow.

No live credentials were read, printed, rotated, or changed.

## Evidence and findings

| ID | Severity | Evidence | Risk | Required action |
|---|---|---|---|---|
| SM-01 | High | `docker-compose.yml`: API and worker both use `env_file: .env`. | Each process receives every value in the file, including credentials unrelated to its role. | Remove broad `env_file` injection. Pass only non-sensitive configuration explicitly and mount only the secrets each service requires. |
| SM-02 | High | Compose builds `DATABASE_URL` using `${POSTGRES_PASSWORD}`. | Database password becomes part of the API/worker environment. | Use a secret-file based database credential path and construct the SQLAlchemy connection without exposing the password in process environment or logs. |
| SM-03 | Medium | PostgreSQL receives `POSTGRES_PASSWORD` as a plain environment value. | Credential can be exposed through privileged container inspection. | Use the official image's `POSTGRES_PASSWORD_FILE` support with a protected secret file. |
| SM-04 | Medium | No root `.gitignore` was present in the inspected repository tree. | Local `.env` and secret files could be accidentally committed. | Add root ignore rules for environment files and secret directories, while allowing checked-in example files. |
| SM-05 | Medium | Environment examples use placeholders but no documented rotation/permissions procedure exists. | Operators may use weak permissions, reuse secrets, or fail to rotate credentials safely. | Document secret generation, ownership/mode, rotation, backup and incident response. |

## Phase 30 change

A root `.gitignore` is added to exclude:
- `.env` and environment-specific local files, while retaining `.env.production.example` and `backend/.env.example`.
- `secrets/` and `.secrets/` directories.
- Python, Node.js, build, cache and local log artifacts.

This prevents common accidental additions but **does not remove secrets already committed** and does not protect secrets on a host.

## Required secure deployment design

Before production use, implement and test the following as a separate controlled change:

1. Store production secret files outside the Git working tree, preferably under a root-owned directory such as `/etc/webnexa/secrets/`.
2. Set directory permissions to `0700` and secret-file permissions to `0600`; grant read access only to the deployment operator and required runtime.
3. Use Compose file-backed secrets for the database password, JWT signing key, login-throttle HMAC key and optional provider credentials. Mount each secret only into the service that needs it.
4. Configure PostgreSQL with `POSTGRES_PASSWORD_FILE`.
5. Update application settings to read mounted secret files and safely construct the async database URL. Ensure special characters in credentials are URL-encoded by a proper URL builder, not string concatenation.
6. Remove broad `env_file: .env` use from API and worker services. Keep non-sensitive settings explicit.
7. Never print environment values, secret file contents, or full database URLs in application logs, CI output, diagnostics or support bundles.
8. Establish a rotation procedure: create replacement credential, update dependent services, verify connectivity, revoke old credential, and record the change without recording the secret itself.
9. Scan current Git history and Actions logs for previously committed credentials. Rotate any credential found; adding ignore rules is not remediation for historical exposure.

## Verification required

- `docker compose config` output must be reviewed for secret values and interpolation.
- Inspect container configuration and verify secret values are not present in `Config.Env`.
- Verify only intended services have each secret mounted.
- Test database connectivity, API startup and worker startup with file-backed secrets.
- Confirm non-root runtime can read only the secrets it needs.
- Confirm logs and CI output do not contain credentials.
- Run secret scanning across all Git history.

## Release gate

**NO-GO for production.** This phase adds repository ignore protections and records evidence, but does not yet migrate Compose or application runtime to file-backed secrets. Do not copy this configuration to production until SM-01 through SM-05 are addressed and verified. No merge, deployment, DNS change, secret rotation or server operation was performed.
