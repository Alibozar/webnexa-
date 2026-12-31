"""Lease-based dispatcher for project-domain outbox events."""
import logging
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import or_, select

from app.db import SessionLocal
from app.models.project_event_outbox import ProjectEventOutbox
from app.services.notifications import enqueue_in_app_notification

logger = logging.getLogger("webnexa.project_event_dispatcher")
MAX_ATTEMPTS = 5
LEASE_SECONDS = 120


def _parse_event_payload(payload: object) -> tuple[list[uuid.UUID], dict]:
    """Validate the versioned envelope before any notification writes."""
    if not isinstance(payload, dict) or type(payload.get("schema_version")) is not int or payload["schema_version"] != 1:
        raise ValueError("Unsupported or malformed project event envelope")
    recipients = payload.get("recipient_ids")
    data = payload.get("data")
    if not isinstance(recipients, list) or not recipients or not isinstance(data, dict):
        raise ValueError("Project event recipients or data are invalid")
    parsed = []
    seen = set()
    for recipient in recipients:
        recipient_id = uuid.UUID(str(recipient))
        if recipient_id not in seen:
            parsed.append(recipient_id)
            seen.add(recipient_id)
    if not parsed:
        raise ValueError("Project event recipients are empty")
    return parsed, data


def _notification_content(event_type: str, data: dict) -> tuple[str, str]:
    if event_type == "project.status_changed.v1":
        name = str(data.get("project_name", "Loyiha"))
        status = str(data.get("status", "yangilandi"))
        return "Loyiha holati yangilandi", f"{name}: yangi holat — {status}."
    if event_type == "project.assigned.v1":
        name = str(data.get("project_name", "Loyiha"))
        return "Sizga loyiha biriktirildi", f"Sizga «{name}» loyihasi biriktirildi."
    if event_type in {"task.created_assigned.v1", "task.assigned.v1"}:
        title = str(data.get("task_title", "Vazifa"))
        return "Sizga vazifa biriktirildi", f"«{title}» vazifasi sizga biriktirildi."
    raise ValueError(f"Unsupported project event type: {event_type}")


async def _claim_project_event():
    async with SessionLocal() as db:
        now = datetime.now(timezone.utc)
        item = await db.scalar(
            select(ProjectEventOutbox)
            .where(
                ProjectEventOutbox.status.in_({"pending", "retry"}),
                or_(ProjectEventOutbox.next_attempt_at.is_(None),
                    ProjectEventOutbox.next_attempt_at <= now),
                or_(ProjectEventOutbox.claimed_until.is_(None),
                    ProjectEventOutbox.claimed_until <= now),
            )
            .order_by(ProjectEventOutbox.created_at.asc())
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if item is None:
            return None
        token = uuid.uuid4()
        item.claim_token = token
        item.claimed_until = now + timedelta(seconds=LEASE_SECONDS)
        payload = (item.id, token, item.event_type, item.payload)
        await db.commit()
        return payload


async def _complete_project_event(event_id, token, *, error_type: str | None = None, permanent: bool = False):
    async with SessionLocal() as db:
        item = await db.scalar(
            select(ProjectEventOutbox).where(
                ProjectEventOutbox.id == event_id,
                ProjectEventOutbox.claim_token == token,
            ).with_for_update()
        )
        if item is None:
            return "claim_lost"
        now = datetime.now(timezone.utc)
        item.claim_token = None
        item.claimed_until = None
        if error_type is None:
            item.status = "published"
            item.published_at = now
            item.last_error = None
            item.next_attempt_at = None
        else:
            item.attempts += 1
            item.last_error = error_type[:1000]
            if permanent or item.attempts >= MAX_ATTEMPTS:
                item.status = "dead_letter"
                item.next_attempt_at = None
            else:
                item.status = "retry"
                item.next_attempt_at = now + timedelta(
                    seconds=min(3600, 30 * 2 ** (item.attempts - 1))
                )
        await db.commit()
        return item.status


async def _dispatch_claim(claim):
    event_id, token, event_type, payload = claim
    try:
        recipients, data = _parse_event_payload(payload)
        title, message = _notification_content(event_type, data)
        async with SessionLocal() as db:
            for recipient_id in recipients:
                await enqueue_in_app_notification(
                    db,
                    recipient_id,
                    event_type,
                    title,
                    message,
                    event_key=f"outbox:{event_id}:{recipient_id}",
                )
            await db.commit()
        return await _complete_project_event(event_id, token)
    except Exception as exc:
        logger.warning("Project event dispatch failed: %s", type(exc).__name__)
        return await _complete_project_event(
            event_id,
            token,
            error_type=type(exc).__name__,
            permanent=isinstance(exc, ValueError),
        )


async def process_project_event_batch(batch_size: int = 25) -> dict[str, int]:
    if batch_size < 1 or batch_size > 500:
        raise ValueError("batch_size must be between 1 and 500")
    counts: dict[str, int] = {}
    for _ in range(batch_size):
        claim = await _claim_project_event()
        if claim is None:
            break
        outcome = await _dispatch_claim(claim)
        counts[outcome] = counts.get(outcome, 0) + 1
    return counts
