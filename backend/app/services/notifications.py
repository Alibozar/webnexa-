from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notifications import Notification

async def enqueue_in_app_notification(db: AsyncSession, recipient_id: UUID, event_type: str, title: str, message: str) -> Notification:
    """Queue an in-app notification in the caller's transaction; never sends external messages."""
    item = Notification(recipient_id=recipient_id, channel="in_app", event_type=event_type,
                        title=title, message=message, status="queued")
    db.add(item)
    await db.flush()
    return item
