"""PostgreSQL integration tests for persistent login throttling."""
import asyncio
import os
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy import delete

from app.core.config import settings
from app.models.login_attempt import LoginAttempt
from app.services.login_throttle import (
    MAX_FAILURES, clear_login_failures, is_login_blocked, record_login_failure,
)

pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture
async def throttle_sessions(monkeypatch):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL integration tests")
    monkeypatch.setattr(settings, "login_throttle_hmac_secret", "integration-test-secret-" + "x" * 32)
    engine = create_async_engine(url, pool_pre_ping=True)
    async with engine.begin() as conn:
        await conn.run_sync(LoginAttempt.metadata.create_all)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    yield sessions
    async with sessions() as session:
        await session.execute(delete(LoginAttempt))
        await session.commit()
    await engine.dispose()


async def test_fifth_failure_blocks_account_and_ip(throttle_sessions):
    async with throttle_sessions() as db:
        assert not await is_login_blocked(db, "phase26-user", "192.0.2.26")
        for _ in range(MAX_FAILURES):
            await record_login_failure(db, "phase26-user", "192.0.2.26")
        assert await is_login_blocked(db, "phase26-user", "192.0.2.26")
        assert await is_login_blocked(db, "another-user", "192.0.2.26")


async def test_success_clears_account_but_preserves_ip_counter(throttle_sessions):
    async with throttle_sessions() as db:
        for _ in range(2):
            await record_login_failure(db, "phase26-account-a", "192.0.2.27")
        await clear_login_failures(db, "phase26-account-a", "192.0.2.27")
        assert not await is_login_blocked(db, "phase26-account-a", "192.0.2.27")
        assert await is_login_blocked(db, "phase26-account-b", "192.0.2.27") is False
        # Two IP failures remain; the account key was removed. Verify row count
        # is exactly one and it is the IP-scoped key.
        from app.services.login_throttle import _keys
        _, ip_key = _keys("phase26-account-a", "192.0.2.27")
        from sqlalchemy import select
        rows = (await db.execute(select(LoginAttempt.key_hash))).scalars().all()
        assert rows == [ip_key]


async def test_concurrent_upserts_do_not_lose_failures(throttle_sessions):
    async def fail_once():
        async with throttle_sessions() as db:
            await record_login_failure(db, "phase26-concurrent", "192.0.2.28")
    await asyncio.gather(*(fail_once() for _ in range(8)))
    from app.services.login_throttle import _keys
    account_key, _ = _keys("phase26-concurrent", "192.0.2.28")
    async with throttle_sessions() as db:
        # Query by the unique HMAC key (the table PK is a UUID).
        from sqlalchemy import select
        row = (await db.execute(select(LoginAttempt).where(LoginAttempt.key_hash == account_key))).scalar_one()
        assert row.attempts == 8
        assert await is_login_blocked(db, "phase26-concurrent", "192.0.2.28")


async def test_cooldown_expiry_and_failure_window_reset(throttle_sessions, monkeypatch):
    from datetime import datetime, timedelta, timezone
    import app.services.login_throttle as throttle
    fixed_now = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(throttle, "_utcnow", lambda: fixed_now)
    async with throttle_sessions() as db:
        for _ in range(MAX_FAILURES):
            await record_login_failure(db, "phase26-expiry", "192.0.2.29")
        assert await is_login_blocked(db, "phase26-expiry", "192.0.2.29")

        # Once the cooldown and failure window have elapsed, the next failure
        # starts a fresh window instead of inheriting the previous block.
        fixed_now = fixed_now + timedelta(minutes=16)
        assert not await is_login_blocked(db, "phase26-expiry", "192.0.2.29")
        await record_login_failure(db, "phase26-expiry", "192.0.2.29")
        from sqlalchemy import select
        account_key, _ = throttle._keys("phase26-expiry", "192.0.2.29")
        row = (await db.execute(
            select(LoginAttempt).where(LoginAttempt.key_hash == account_key)
        )).scalar_one()
        assert row.attempts == 1
        assert row.blocked_until is None
        assert row.window_started_at == fixed_now
