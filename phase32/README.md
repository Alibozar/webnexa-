# WEBNEXA — Phase 32: PostgreSQL CI & Outbox Reliability Gate

## Goal
Make the Phase 31 PostgreSQL concurrency suite executable automatically against a disposable PostgreSQL 16 service on GitHub Actions. This phase adds a CI workflow and static contract checks; it does not run or mutate any production database.

## CI behavior
- Starts an isolated PostgreSQL 16 service for each workflow job.
- Installs the Phase 31 test dependencies.
- Sets `PYTHONPATH=phase29` so integration tests import the Phase 29 ORM/repository implementation.
- Sets `WEBNEXA_TEST_DATABASE_URL` to the disposable service.
- Runs Phase 31 integration tests and Phase 32 static checks with pytest-asyncio auto mode.

## Local equivalent
```bash
docker compose -f phase31/docker-compose.test.yml up -d --wait
python -m pip install -r phase31/requirements-test.txt
PYTHONPATH=phase29 WEBNEXA_TEST_DATABASE_URL='postgresql+asyncpg://webnexa_test:webnexa_test@localhost:55432/webnexa_test' python -m pytest -q --asyncio-mode=auto phase31/tests phase32/tests
docker compose -f phase31/docker-compose.test.yml down -v
```

## Safety
Use only the disposable test database. Never provide production credentials to this workflow. It does not run Alembic migrations, deploy a worker, invoke the posting API, or change server/DNS/domain configuration.

## Acceptance
The workflow is accepted only when GitHub Actions actually reports a successful run. Creating this workflow file alone is not proof that PostgreSQL tests passed.
