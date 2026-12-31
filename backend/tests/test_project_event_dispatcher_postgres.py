"""PostgreSQL integration tests for project outbox worker claiming."""
import asyncio
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models.project_event_outbox import ProjectEventOutbox


@pytest_asyncio.fixture
async def outbox_sessions(monkeypatch):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL integration tests")

    engine = create_async_engine(url, pool_pre_ping=True)
    async with engine.begin() as conn:
        await conn.run_sync(ProjectEventOutbox.__table__.create, checkfirst=True)

    sessions = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr("app.services.project_event_dispatcher.SessionLocal", sessions)
    yield sessions

    async with sessions() as db:
        await db.execute(delete(ProjectEventOutbox))
        await db.commit()
    await engine.dispose()


def _event(event_id):
    return ProjectEventOutbox(
        id=event_id,
        event_type="project.assigned.v1",
        aggregate_type="project",
        aggregate_id=uuid4(),
        payload={
            "schema_version": 1,
            "producer": "project-service",
            "aggregate_id": str(uuid4()),
            "recipient_ids": [str(uuid4())],
            "data": {"project_name": "Worker lease test"},
        },
        status="pending",
    )


@pytest.mark.asyncio
async def test_parallel_workers_claim_distinct_outbox_rows(outbox_sessions):
    event_ids = [uuid4(), uuid4()]
    async with outbox_sessions() as db:
        db.add_all([_event(event_id) for event_id in event_ids])
        await db.commit()

    from app.services.project_event_dispatcher import _claim_project_event

    claims = await asyncio.gather(_claim_project_event(), _claim_project_event())

    assert all(claim is not None for claim in claims)
    claimed_ids = [claim[0] for claim in claims]
    assert len(set(claimed_ids)) == 2
    assert set(claimed_ids) == set(event_ids)
    assert all(claim[1] is not None for claim in claims)


@pytest.mark.asyncio
async def test_active_lease_prevents_second_claim(outbox_sessions):
    event_id = uuid4()
    async with outbox_sessions() as db:
        db.add(_event(event_id))
        await db.commit()

    from app.services.project_event_dispatcher import _claim_project_event

    first_claim = await _claim_project_event()
    second_claim = await _claim_project_event()

    assert first_claim is not None
    assert first_claim[0] == event_id
    assert second_claim is None


@pytest.mark.asyncio
async def test_expired_lease_can_be_reclaimed_with_new_token(outbox_sessions):
    event_id = uuid4()
    async with outbox_sessions() as db:
        db.add(_event(event_id))
        await db.commit()

    from app.services.project_event_dispatcher import _claim_project_event

    first_claim = await _claim_project_event()
    assert first_claim is not None

    async with outbox_sessions() as db:
        item = await db.get(ProjectEventOutbox, event_id)
        item.claimed_until = datetime.now(timezone.utc) - timedelta(seconds=1)
        await db.commit()

    second_claim = await _claim_project_event()
    assert second_claim is not None
    assert second_claim[0] == event_id
    assert second_claim[1] != first_claim[1]


@pytest.mark.asyncio
async def test_stale_claim_token_cannot_complete_reclaimed_event(outbox_sessions):
    event_id = uuid4()
    async with outbox_sessions() as db:
        db.add(_event(event_id))
        await db.commit()

    from app.services.project_event_dispatcher import (
        _claim_project_event,
        _complete_project_event,
    )

    first_claim = await _claim_project_event()
    assert first_claim is not None

    async with outbox_sessions() as db:
        item = await db.get(ProjectEventOutbox, event_id)
        item.claimed_until = datetime.now(timezone.utc) - timedelta(seconds=1)
        await db.commit()

    second_claim = await _claim_project_event()
    assert second_claim is not None
    assert second_claim[1] != first_claim[1]

    stale_result = await _complete_project_event(event_id, first_claim[1])
    assert stale_result == "claim_lost"

    async with outbox_sessions() as db:
        item = await db.get(ProjectEventOutbox, event_id)
        assert item.status == "pending"
        assert item.claim_token == second_claim[1]

    fresh_result = await _complete_project_event(event_id, second_claim[1])
    assert fresh_result == "published"


@pytest.mark.asyncio
async def test_parallel_workers_cannot_claim_the_same_outbox_row(outbox_sessions):
    event_id = uuid4()
    async with outbox_sessions() as db:
        db.add(_event(event_id))
        await db.commit()

    from app.services.project_event_dispatcher import _claim_project_event

    claims = await asyncio.gather(
        _claim_project_event(),
        _claim_project_event(),
    )

    successful_claims = [claim for claim in claims if claim is not None]
    assert len(successful_claims) == 1
    assert successful_claims[0][0] == event_id
    assert successful_claims[0][1] is not None
