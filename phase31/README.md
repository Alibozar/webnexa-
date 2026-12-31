# WEBNEXA — Phase 31: PostgreSQL Integration & Concurrency Test Kit

Opt-in PostgreSQL integration suite for outbox row claims, concurrent workers, lease recovery, retry/dead-letter transitions, and idempotency uniqueness.

Run against a disposable PostgreSQL instance:

```bash
docker compose -f docker-compose.test.yml up -d --wait
python -m pip install -r requirements-test.txt
WEBNEXA_TEST_DATABASE_URL='postgresql+asyncpg://webnexa_test:webnexa_test@localhost:55432/webnexa_test' python -m pytest -q tests/test_postgres_outbox_integration.py
docker compose -f docker-compose.test.yml down -v
```

This is a test kit, not evidence that the remote database has passed the suite. It expects Phase 29 modules importable as `backend.app.*`. It does not run migrations, alter live databases, deploy workers, or contact the posting API. Never point it at production.