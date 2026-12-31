"""PostgreSQL integration tests for project outbox worker claiming."""
import asyncio
import os
from datetime import datetime, timezone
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


@pytest.mark.asyncio
async def test_parallel_workers_claim_distinct_outbox_rows(outbox_sessions):
    now = datetime.now(timezone.utc)
    event_ids = [uuid4(), uuid4()]

    async with outbox_sessions() as db:
        db.add_all([
            ProjectEventOutbox(
                id=event_id,
                event_type="project.assigned.v1",
                aggregate_type="project",
                aggregate_id=uuid4(),
                payload={
                    "schema_version": 1,
                    "producer": "project-service",
                    "aggregate_id": str(uuid4()),
                    "recipient_ids": [str(uuid4())],
                    "data": {"project_name": "Parallel claim test"},
                },
                status="pending",
                created_at=now,
            )
            for event_id in event_ids
        ])
        await db.commit()

    from app.services.project_event_dispatcher import _claim_project_event

    claims = await asyncio.gather(_claim_project_event(), _claim_project_event())

    assert all(claim is not None for claim in claims)
    claimed_ids = [claim[0] for claim in claims]
    assert len(set(claimed_ids)) == 2
    assert set(claimed_ids) == set(event_ids)
    assert all(claim[1] is not None for claim in claims)


@pytest.mark.asyncio
async def test_claimed_event_is_not_available_to_another_worker(outbox_sessions):
    event_id = uuid4()
    async with outbox_sessions() as db:
        db.add(ProjectEventOutbox(
            id=event_id,
            event_type="project.assigned.v1",
            aggregate_type="project",
            aggregate_id=uuid4(),
            payload={
                "schema_version": 1,
                "producer": "project-service",
                "aggregate_id": str(uuid4()),
                "recipient_ids": [str(uuid4())],
                "data": {"project_name": "Lease test"},
            },
            status="pending",
        ))
        await db.commit()

    from app.services.project_event_dispatcher import _claim_project_event

    first_claim = await _claim_project_event()
    second_claim = await _claim_project_event()

    assert first_claim is not None
    assert first_claim[0] == event_id
    assert second_claim is None
