from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notifications import Notification

async def emit_workflow_notification(
    db: AsyncSession, *, recipient_ids: list[UUID], event_key: str,
    event_type: str, title: str, message: str,
) -> None:
    """Persist deduplicated in-app workflow notifications in the caller's transaction."""
    for recipient_id in set(recipient_ids):
        db.add(Notification(
            recipient_id=recipient_id, channel="in_app", event_key=f"{event_key}:{recipient_id}",
            event_type=event_type, title=title, message=message, status="queued",
        ))
    await db.flush()
