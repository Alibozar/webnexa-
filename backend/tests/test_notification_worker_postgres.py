"""PostgreSQL integration tests for notification delivery leases."""
import asyncio
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy import delete, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models.notifications import Notification


@pytest_asyncio.fixture
async def notification_sessions(monkeypatch):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL integration tests")

    engine = create_async_engine(url, pool_pre_ping=True)
    async with engine.begin() as conn:
        # Notification has a users.id FK. The CI database is disposable; create
        # the minimal referenced table if the full application schema is absent.
        await conn.execute(text(
            "CREATE TABLE IF NOT EXISTS users (id UUID PRIMARY KEY)"
        ))
        await conn.run_sync(Notification.__table__.create, checkfirst=True)

    sessions = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr("app.services.notification_worker.SessionLocal", sessions)
    created_ids = []
    created_user_ids = []
    yield sessions, created_ids, created_user_ids

    async with sessions() as db:
        if created_ids:
            await db.execute(delete(Notification).where(Notification.id.in_(created_ids)))
        if created_user_ids:
            for user_id in created_user_ids:
                await db.execute(
                    text("DELETE FROM users WHERE id = :user_id"),
                    {"user_id": user_id},
                )
        await db.commit()
    await engine.dispose()


def _notification(notification_id, user_id):
    return Notification(
        id=notification_id,
        recipient_id=user_id,
        channel="email",
        event_type="integration.test",
        title="Lease test",
        message="PostgreSQL notification worker integration test",
        status="queued",
    )


async def _insert_notifications(sessions, rows):
    async with sessions() as db:
        for row in rows:
            await db.execute(
                text(
                    "INSERT INTO users "
                    "(id, username, email, full_name, hashed_password, role, is_active, is_superuser) "
                    "VALUES (:user_id, :username, :email, :full_name, :hashed_password, :role, TRUE, FALSE)"
                ),
                {
                    "user_id": row.recipient_id,
                    "username": f"worker-test-{row.recipient_id}",
                    "email": f"worker-test-{row.recipient_id}@example.test",
                    "full_name": "Worker Integration Test",
                    "hashed_password": "not-a-real-password-hash",
                    "role": "sales",
                },
            )
        db.add_all(rows)
        await db.commit()


@pytest.mark.asyncio
async def test_parallel_notification_workers_claim_distinct_rows(notification_sessions):
    sessions, created_ids, created_users = notification_sessions
    ids = [uuid4(), uuid4()]
    user_ids = [uuid4(), uuid4()]
    created_ids.extend(ids)
    created_users.extend(user_ids)
    await _insert_notifications(
        sessions, [_notification(row_id, user_id) for row_id, user_id in zip(ids, user_ids)]
    )

    from app.services.notification_worker import _claim_notification
    claims = await asyncio.gather(_claim_notification(), _claim_notification())

    assert all(claim is not None for claim in claims)
    assert {claim[0] for claim in claims} == set(ids)
    assert len({claim[1] for claim in claims}) == 2


@pytest.mark.asyncio
async def test_parallel_notification_workers_cannot_claim_same_row(notification_sessions):
    sessions, created_ids, created_users = notification_sessions
    row_id, user_id = uuid4(), uuid4()
    created_ids.append(row_id)
    created_users.append(user_id)
    await _insert_notifications(sessions, [_notification(row_id, user_id)])

    from app.services.notification_worker import _claim_notification
    claims = await asyncio.gather(_claim_notification(), _claim_notification())
    successful = [claim for claim in claims if claim is not None]

    assert len(successful) == 1
    assert successful[0][0] == row_id
    assert successful[0][1] is not None


@pytest.mark.asyncio
async def test_expired_notification_lease_reclaims_and_rejects_stale_token(notification_sessions):
    sessions, created_ids, created_users = notification_sessions
    row_id, user_id = uuid4(), uuid4()
    created_ids.append(row_id)
    created_users.append(user_id)
    await _insert_notifications(sessions, [_notification(row_id, user_id)])

    from app.services.notification_worker import _claim_notification, _complete_notification
    first = await _claim_notification()
    assert first is not None and first[0] == row_id

    async with sessions() as db:
        row = await db.get(Notification, row_id)
        row.claimed_until = datetime.now(timezone.utc) - timedelta(seconds=1)
        await db.commit()

    second = await _claim_notification()
    assert second is not None and second[0] == row_id
    assert second[1] != first[1]
    assert await _complete_notification(row_id, first[1], status="delivered") == "claim_lost"
    assert await _complete_notification(row_id, second[1], status="delivered") == "delivered"
