from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notifications import Notification
from app.models.user import User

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

async def project_recipient_ids(db: AsyncSession, project_owner_id: UUID, client_id: UUID, extra_ids: list[UUID] | None = None) -> list[UUID]:
    result = await db.execute(select(User.id).where(User.client_id == client_id, User.is_active.is_(True)))
    return list({project_owner_id, *(extra_ids or []), *result.scalars().all()})
