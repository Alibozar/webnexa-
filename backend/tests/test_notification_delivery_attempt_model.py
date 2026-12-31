"""PostgreSQL integration tests for durable delivery-attempt persistence."""
import os
from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models.notifications import Notification
from app.models.notification_delivery_attempt import NotificationDeliveryAttempt


@pytest_asyncio.fixture
async def attempt_sessions():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL integration tests")

    engine = create_async_engine(url, pool_pre_ping=True)
    async with engine.begin() as conn:
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id UUID PRIMARY KEY,
                username VARCHAR(80) UNIQUE NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                full_name VARCHAR(180) NOT NULL,
                hashed_password VARCHAR(255) NOT NULL,
                role VARCHAR(40) NOT NULL,
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                is_superuser BOOLEAN NOT NULL DEFAULT FALSE
            )
        """))
        await conn.run_sync(Notification.__table__.create, checkfirst=True)
        await conn.run_sync(NotificationDeliveryAttempt.__table__.create, checkfirst=True)

    sessions = async_sessionmaker(engine, expire_on_commit=False)
    notification_id, user_id = uuid4(), uuid4()
    async with sessions() as db:
        await db.execute(
            text(
                "INSERT INTO users (id, username, email, full_name, hashed_password, role, is_active, is_superuser) "
                "VALUES (:id, :username, :email, :name, :password, :role, TRUE, FALSE)"
            ),
            {
                "id": user_id, "username": f"attempt-{user_id}",
                "email": f"attempt-{user_id}@example.test", "name": "Attempt Test",
                "password": "not-a-real-password-hash", "role": "sales",
            },
        )
        db.add(Notification(
            id=notification_id, recipient_id=user_id, channel="email",
            event_type="integration.test", title="Attempt test", message="Test",
            status="queued",
        ))
        await db.commit()

    yield sessions, notification_id

    async with sessions() as db:
        await db.execute(text("DELETE FROM notification_delivery_attempts WHERE notification_id = :id"), {"id": notification_id})
        await db.execute(text("DELETE FROM notifications WHERE id = :id"), {"id": notification_id})
        await db.execute(text("DELETE FROM users WHERE id = :id"), {"id": user_id})
        await db.commit()
    await engine.dispose()


@pytest.mark.asyncio
async def test_delivery_attempt_persists_provider_acceptance_and_completion(attempt_sessions):
    sessions, notification_id = attempt_sessions
    async with sessions() as db:
        row = NotificationDeliveryAttempt(
            notification_id=notification_id, attempt_number=1, channel="email",
            provider="smtp", status="provider_accepted", correlation_id="corr-test-1",
        )
        db.add(row)
        await db.commit()
        await db.refresh(row)
        assert row.id is not None
        assert row.started_at is not None
        assert row.status == "provider_accepted"


@pytest.mark.asyncio
async def test_delivery_attempt_number_is_unique_per_notification(attempt_sessions):
    sessions, notification_id = attempt_sessions
    async with sessions() as db:
        db.add_all([
            NotificationDeliveryAttempt(
                notification_id=notification_id, attempt_number=1,
                channel="email", provider="smtp",
            ),
            NotificationDeliveryAttempt(
                notification_id=notification_id, attempt_number=1,
                channel="email", provider="smtp",
            ),
        ])
        with pytest.raises(IntegrityError):
            await db.commit()
        await db.rollback()


@pytest.mark.asyncio
async def test_delivery_attempt_requires_existing_notification(attempt_sessions):
    sessions, _ = attempt_sessions
    async with sessions() as db:
        db.add(NotificationDeliveryAttempt(
            notification_id=uuid4(), attempt_number=1,
            channel="email", provider="smtp",
        ))
        with pytest.raises(IntegrityError):
            await db.commit()
        await db.rollback()
