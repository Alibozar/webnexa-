"""PostgreSQL integration coverage for Telegram webhook replay protection."""
import asyncio
import os
import pytest
import pytest_asyncio
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models.telegram_webhook_update import TelegramWebhookUpdate


@pytest_asyncio.fixture
async def webhook_sessions():
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL integration tests")
    engine = create_async_engine(url, pool_pre_ping=True)
    async with engine.begin() as conn:
        await conn.run_sync(TelegramWebhookUpdate.metadata.create_all)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    yield sessions
    async with sessions() as db:
        await db.execute(delete(TelegramWebhookUpdate))
        await db.commit()
    await engine.dispose()


@pytest.mark.asyncio
async def test_replayed_update_id_is_claimed_only_once(webhook_sessions):
    async with webhook_sessions() as db:
        first = await db.execute(
            pg_insert(TelegramWebhookUpdate)
            .values(update_id=900001)
            .on_conflict_do_nothing(index_elements=[TelegramWebhookUpdate.update_id])
            .returning(TelegramWebhookUpdate.update_id)
        )
        await db.commit()
        assert first.scalar_one_or_none() == 900001

    async with webhook_sessions() as db:
        replay = await db.execute(
            pg_insert(TelegramWebhookUpdate)
            .values(update_id=900001)
            .on_conflict_do_nothing(index_elements=[TelegramWebhookUpdate.update_id])
            .returning(TelegramWebhookUpdate.update_id)
        )
        await db.commit()
        assert replay.scalar_one_or_none() is None


@pytest.mark.asyncio
async def test_concurrent_duplicate_updates_have_one_winner(webhook_sessions):
    async def claim():
        async with webhook_sessions() as db:
            result = await db.execute(
                pg_insert(TelegramWebhookUpdate)
                .values(update_id=900002)
                .on_conflict_do_nothing(index_elements=[TelegramWebhookUpdate.update_id])
                .returning(TelegramWebhookUpdate.update_id)
            )
            await db.commit()
            return result.scalar_one_or_none()

    results = await asyncio.gather(*(claim() for _ in range(8)))
    assert results.count(900002) == 1
    assert results.count(None) == 7
