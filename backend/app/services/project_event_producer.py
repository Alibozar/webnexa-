"""Transactional producer for project-domain events.

The caller owns the AsyncSession and transaction. This module never commits.
"""
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.project_event_outbox import ProjectEventOutbox
from app.services.project_event_contracts import ProjectEventEnvelopeV1

SUPPORTED_PROJECT_EVENTS = frozenset({
    "project.status_changed.v1",
    "project.assigned.v1",
    "task.created_assigned.v1",
    "task.assigned.v1",
})


async def enqueue_project_event(
    db: AsyncSession,
    *,
    event_type: str,
    aggregate_type: str,
    aggregate_id: UUID,
    recipient_ids: list[UUID],
    payload: dict[str, Any],
) -> ProjectEventOutbox:
    """Add one versioned event to the caller's transaction without committing."""
    if event_type not in SUPPORTED_PROJECT_EVENTS:
        raise ValueError(f"Unsupported project event type: {event_type}")
    if aggregate_type not in {"project", "task"}:
        raise ValueError("aggregate_type must be 'project' or 'task'")
    if not recipient_ids:
        raise ValueError("At least one recipient is required")

    recipients = sorted({str(recipient_id) for recipient_id in recipient_ids})
    if not recipients:
        raise ValueError("At least one unique recipient is required")

    envelope = ProjectEventEnvelopeV1(
        schema_version=1,
        producer="project-service",
        aggregate_id=aggregate_id,
        recipient_ids=[UUID(value) for value in recipients],
        data=payload,
    )
    event = ProjectEventOutbox(
        event_type=event_type,
        aggregate_type=aggregate_type,
        aggregate_id=aggregate_id,
        payload=envelope.model_dump(mode="json"),
        status="pending",
        attempts=0,
    )
    db.add(event)
    await db.flush()
    return event
