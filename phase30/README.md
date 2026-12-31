# WEBNEXA — Phase 30: Outbox Runtime & Scheduler

Adds a long-running async runtime around the Phase 28 worker, with session-per-operation repository construction, bounded polling, graceful stop, and explicit transaction boundaries.

- `backend/app/outbox_runtime.py`: runtime configuration, polling loop and graceful stop.
- `backend/app/outbox_session_repository.py`: fresh AsyncSession per operation; commits claim before network I/O.
- `tests/test_phase30_runtime.py`: isolated async contract tests.

The claim transaction is committed before HTTP posting. Delivery/failure transitions commit independently. Tests use fakes and do not prove PostgreSQL locking or real network behavior. No DB URL, credentials, scheduler service, container, systemd unit, or production deployment is configured.
