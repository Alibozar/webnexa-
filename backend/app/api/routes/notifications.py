from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, require_permission
from app.core.permissions import Permission
from app.db import get_db
from app.models.notifications import Notification
from app.models.user import User
from app.schemas.notifications import NotificationCreate, NotificationRead

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.get("/me", response_model=list[NotificationRead])
async def my_notifications(db: Annotated[AsyncSession, Depends(get_db)],
                           actor: Annotated[User, Depends(get_current_user)]):
    result = await db.execute(select(Notification).where(Notification.recipient_id == actor.id)
                              .order_by(Notification.created_at.desc()).limit(100))
    return list(result.scalars().all())

@router.patch("/{notification_id}/read", response_model=NotificationRead)
async def mark_read(notification_id: UUID, db: Annotated[AsyncSession, Depends(get_db)],
                    actor: Annotated[User, Depends(get_current_user)]):
    item = await db.scalar(select(Notification).where(Notification.id == notification_id,
                                                       Notification.recipient_id == actor.id))
    if item is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    if not item.is_read:
        item.is_read = True
        item.read_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(item)
    return item

@router.post("", response_model=NotificationRead, status_code=201)
async def create_in_app_notification(payload: NotificationCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.USERS_WRITE))]):
    recipient = await db.get(User, payload.recipient_id)
    if recipient is None or not recipient.is_active:
        raise HTTPException(status_code=404, detail="Active recipient not found")
    item = Notification(recipient_id=recipient.id, channel="in_app", event_type=payload.event_type,
                        title=payload.title.strip(), message=payload.message.strip(), status="queued")
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item
