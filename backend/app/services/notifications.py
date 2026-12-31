from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notifications import Notification


async def enqueue_in_app_notification(
    db: AsyncSession,
    recipient_id: UUID,
    event_type: str,
    title: str,
    message: str,
    *,
    event_key: str | None = None,
) -> Notification:
    """Queue an in-app notification in the caller's transaction.

    When event_key is provided, PostgreSQL's unique constraint makes repeated
    enqueue attempts idempotent. The caller remains responsible for committing
    the surrounding business transaction.
    """
    values = {
        "recipient_id": recipient_id,
        "channel": "in_app",
        "event_type": event_type,
        "title": title,
        "message": message,
        "status": "queued",
    }
    if event_key is None:
        item = Notification(**values)
        db.add(item)
        await db.flush()
        return item

    normalized_key = event_key.strip()
    if not normalized_key or len(normalized_key) > 180:
        raise ValueError("event_key must contain 1 to 180 non-whitespace characters")

    statement = (
        pg_insert(Notification)
        .values(**values, event_key=normalized_key)
        .on_conflict_do_nothing(index_elements=[Notification.event_key])
        .returning(Notification.id)
    )
    inserted_id = (await db.execute(statement)).scalar_one_or_none()
    if inserted_id is not None:
        item = await db.scalar(select(Notification).where(Notification.id == inserted_id))
    else:
        item = await db.scalar(
            select(Notification).where(Notification.event_key == normalized_key)
        )
    if item is None:
        raise RuntimeError("Notification idempotency conflict could not be resolved")
    if item.recipient_id != recipient_id:
        raise ValueError("event_key is already used by a different recipient")
    return item
