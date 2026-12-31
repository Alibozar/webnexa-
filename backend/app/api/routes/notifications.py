from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, require_permission
from app.core.permissions import Permission
from app.db import get_db
from app.models.notifications import Notification
from app.services.notifications import enqueue_in_app_notification
from app.models.notification_preferences import NotificationPreference
from app.models.user import User
from app.schemas.notifications import (
    NotificationCreate, NotificationRead, NotificationPreferenceRead,
    NotificationPreferenceUpdate,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.get("/me", response_model=list[NotificationRead])
async def my_notifications(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(get_current_user)],
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    result = await db.execute(
        select(Notification).where(Notification.recipient_id == actor.id)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .limit(limit).offset(offset)
    )
    return list(result.scalars().all())

@router.get("/unread-count")
async def unread_count(db: Annotated[AsyncSession, Depends(get_db)],
                       actor: Annotated[User, Depends(get_current_user)]):
    count = await db.scalar(
        select(func.count()).select_from(Notification).where(
            Notification.recipient_id == actor.id, Notification.is_read.is_(False)
        )
    )
    return {"unread_count": count or 0}

@router.patch("/read-all")
async def mark_all_read(db: Annotated[AsyncSession, Depends(get_db)],
                        actor: Annotated[User, Depends(get_current_user)]):
    now = datetime.now(timezone.utc)
    result = await db.execute(
        update(Notification).where(
            Notification.recipient_id == actor.id, Notification.is_read.is_(False)
        ).values(is_read=True, read_at=now)
    )
    await db.commit()
    return {"updated": result.rowcount or 0}

@router.get("/preferences/me", response_model=NotificationPreferenceRead)
async def get_my_preferences(db: Annotated[AsyncSession, Depends(get_db)],
                             actor: Annotated[User, Depends(get_current_user)]):
    preference = await db.scalar(
        select(NotificationPreference).where(NotificationPreference.user_id == actor.id)
    )
    if preference is None:
        preference = NotificationPreference(user_id=actor.id)
        db.add(preference)
        await db.commit()
        await db.refresh(preference)
    return preference

@router.patch("/preferences/me", response_model=NotificationPreferenceRead)
async def update_my_preferences(
    payload: NotificationPreferenceUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(get_current_user)],
):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No preference changes supplied")
    preference = await db.scalar(
        select(NotificationPreference).where(NotificationPreference.user_id == actor.id)
    )
    if preference is None:
        preference = NotificationPreference(user_id=actor.id)
        db.add(preference)
    now = datetime.now(timezone.utc)
    for field, value in changes.items():
        setattr(preference, field, value)
        if field == "email_opt_in":
            preference.email_consent_at = now if value else None
        elif field == "telegram_opt_in":
            preference.telegram_consent_at = now if value else None
    await db.commit()
    await db.refresh(preference)
    return preference

@router.patch("/{notification_id}/read", response_model=NotificationRead)
async def mark_read(notification_id: UUID, db: Annotated[AsyncSession, Depends(get_db)],
                    actor: Annotated[User, Depends(get_current_user)]):
    item = await db.scalar(select(Notification).where(
        Notification.id == notification_id, Notification.recipient_id == actor.id
    ))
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
    try:
        item = await enqueue_in_app_notification(
            db, recipient.id, payload.event_type, payload.title.strip(), payload.message.strip(),
            event_key=payload.event_key,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail="Notification event key conflict") from exc
    await db.commit()
    await db.refresh(item)
    return item

# Operational endpoints are restricted to users with USERS_WRITE (owner/admin).
# They intentionally omit notification content, recipient identifiers and destinations.
@router.get("/ops/summary")
async def notification_ops_summary(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.USERS_WRITE))],
):
    rows = (await db.execute(
        select(Notification.channel, Notification.status, func.count())
        .where(Notification.channel.in_({"email", "telegram"}))
        .group_by(Notification.channel, Notification.status)
    )).all()
    by_channel: dict[str, dict[str, int]] = {"email": {}, "telegram": {}}
    totals: dict[str, int] = {}
    for channel, status_value, count in rows:
        by_channel.setdefault(channel, {})[status_value] = count
        totals[status_value] = totals.get(status_value, 0) + count
    return {"channels": by_channel, "totals": totals}


@router.get("/ops/dead-letter")
async def notification_dead_letters(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.USERS_WRITE))],
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    result = await db.execute(
        select(Notification)
        .where(
            Notification.channel.in_({"email", "telegram"}),
            Notification.status == "dead_letter",
        )
        .order_by(Notification.created_at.desc(), Notification.id.desc())
        .limit(limit).offset(offset)
    )
    items = list(result.scalars().all())
    return {
        "items": [
            {
                "id": str(item.id),
                "channel": item.channel,
                "event_type": item.event_type,
                "status": item.status,
                "attempts": item.attempts,
                "error_present": bool(item.last_error),
                "created_at": item.created_at,
                "next_attempt_at": item.next_attempt_at,
            }
            for item in items
        ],
        "limit": limit,
        "offset": offset,
    }


@router.post("/ops/dead-letter/{notification_id}/requeue")
async def requeue_dead_letter(
    notification_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.USERS_WRITE))],
):
    result = await db.execute(
        update(Notification)
        .where(
            Notification.id == notification_id,
            Notification.channel.in_({"email", "telegram"}),
            Notification.status == "dead_letter",
        )
        .values(
            status="queued",
            attempts=0,
            last_error=None,
            next_attempt_at=None,
            delivered_at=None,
        )
        .returning(Notification.id)
    )
    requeued_id = result.scalar_one_or_none()
    if requeued_id is None:
        await db.rollback()
        raise HTTPException(status_code=404, detail="Dead-letter notification not found")
    await db.commit()
    return {"id": str(requeued_id), "status": "queued"}

