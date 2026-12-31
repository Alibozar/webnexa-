# Production secret management — phase 31

## Implemented

- Removed the broad `.env` injection from the API and worker services.
- Replaced the PostgreSQL password environment variable with `POSTGRES_PASSWORD_FILE`.
- Added Compose file-backed secrets for the database password, JWT signing key, login-throttle HMAC key, SMTP password, Telegram bot token, and Telegram webhook secret.
- Mounted only the secrets each service needs. The database password is mounted under the backend setting name `database_password`.
- Added a secrets-backed database URL builder using SQLAlchemy `URL.create`; this safely handles special characters in passwords.
- Updated application DB initialization and Alembic to use the resolved URL.
- Removed secret-value placeholders from `.env.production.example`; it now documents non-secret settings and required secret filenames.

## Host setup (not executed)

1. Copy `.env.production.example` to the deployment host's `.env` and set the non-secret values.
2. Create the directory referenced by `WEBNEXA_SECRETS_DIR` (default `./secrets`) outside version control.
3. Create these six files with independently generated values:
   - `postgres_password`
   - `jwt_secret_key`
   - `login_throttle_hmac_secret`
   - `smtp_password`
   - `telegram_bot_token`
   - `telegram_webhook_secret`
4. Keep the host directory restricted to administrators. File-backed Compose secrets in non-Swarm Compose are bind-mounted files; do not assume the Compose `uid`, `gid`, or `mode` options can override host bind-mount permissions. Verify read access for the actual container identities (PostgreSQL and backend UID 10001) using host ACLs or an equivalent least-privilege mechanism. Do not make secret files world-readable.
5. Run `docker compose config` and review the rendered configuration without printing or sharing secret file contents. Then perform a controlled staging startup and verify the services can read their secrets.

## Important operational notes

- The same database password file is mounted into PostgreSQL as `postgres_password` and into API/worker as `database_password`; this keeps the database credential synchronized.
- SMTP and Telegram provider secrets are mounted as files, while non-secret provider settings remain environment variables. Leave provider settings blank when the integrations are not configured.
- Secret files are required by the Compose project even when optional notification providers are disabled, because Compose resolves all declared file-backed secret sources. For unused providers, create empty restricted files; do not put placeholder text into active provider credentials.
- Changing the PostgreSQL password file alone does not change the password stored by an already initialized PostgreSQL data volume. Rotate the database role password in a controlled maintenance procedure and update the file together.
- This implementation does not configure Swarm, an external secret manager, host ACLs, TLS, DNS, or production deployment.
- No production secret values were created, accessed, logged, rotated, or committed in this phase.

## Verification status

Code changes are committed to the audit branch. Runtime verification with Docker Compose, backend tests, migration tests, and CI for the final commit must still be completed. Do not treat this phase as production-ready until those checks pass and host file permissions have been verified.
