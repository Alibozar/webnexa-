import asyncio
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from app.models.project_event_outbox import ProjectEventOutbox
from app.services.project_event_producer import enqueue_project_event


def test_enqueue_project_event_uses_callers_session_without_commit():
    db = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()
    recipient_a, recipient_b, aggregate_id = uuid4(), uuid4(), uuid4()

    async def run():
            return await enqueue_project_event(
            db,
            event_type="project.status_changed.v1",
            aggregate_type="project",
            aggregate_id=aggregate_id,
            recipient_ids=[recipient_b, recipient_a, recipient_a],
            payload={"status": "active"},
        )

    event = asyncio.run(run())

    assert isinstance(event, ProjectEventOutbox)
    assert event.aggregate_id == aggregate_id
    assert event.status == "pending"
    assert event.payload["schema_version"] == 1
    assert event.payload["producer"] == "project-service"
    assert event.payload["recipient_ids"] == sorted([str(recipient_a), str(recipient_b)])
    assert event.payload["data"] == {"status": "active"}
    db.add.assert_called_once_with(event)
    db.flush.assert_awaited_once()
    db.commit.assert_not_awaited()


def test_enqueue_project_event_rejects_unknown_event_type():
    db = MagicMock()
    db.flush = AsyncMock()

    async def run():
        try:
            await enqueue_project_event(
                db,
                event_type="project.deleted.v1",
                aggregate_type="project",
                aggregate_id=uuid4(),
                recipient_ids=[uuid4()],
                payload={},
            )
        except ValueError as exc:
            assert "Unsupported project event type" in str(exc)
        else:
            raise AssertionError("unknown event type must fail")

    asyncio.run(run())
    db.add.assert_not_called()
    db.flush.assert_not_awaited()


def test_enqueue_project_event_requires_recipients():
    db = MagicMock()
    db.flush = AsyncMock()

    async def run():
        try:
            await enqueue_project_event(
                db,
                event_type="task.assigned.v1",
                aggregate_type="task",
                aggregate_id=uuid4(),
                recipient_ids=[],
                payload={},
            )
        except ValueError as exc:
            assert "At least one recipient" in str(exc)
        else:
            raise AssertionError("empty recipients must fail")

    asyncio.run(run())
    db.add.assert_not_called()
    db.flush.assert_not_awaited()
