from datetime import datetime, timedelta, timezone
import hmac
from typing import Annotated, Any
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import func, select, text as sql_text
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.core.config import settings
from app.db import get_db
from app.models.notification_verification import NotificationVerificationChallenge
from app.models.user import User
from app.services.message_providers import SMTPEmailProvider
from app.services.notification_verification import create_verification_token, token_digest, challenge_expiry

router = APIRouter(prefix="/notification-verification", tags=["notification-verification"])
REQUEST_WINDOW = timedelta(minutes=15)
MAX_REQUESTS_PER_WINDOW = 3


async def _enforce_request_limit(db: AsyncSession, actor: User, channel: str) -> None:
    # Serialize requests for the same user/channel until the caller commits or rolls back.
    # PostgreSQL transaction-scoped advisory locks prevent concurrent count-then-insert races.
    lock_key = f"notification-verification:{actor.id}:{channel}"
    await db.execute(
        sql_text("SELECT pg_advisory_xact_lock(hashtextextended(:lock_key, 0))"),
        {"lock_key": lock_key},
    )
    since = datetime.now(timezone.utc) - REQUEST_WINDOW
    count = await db.scalar(
        select(func.count(NotificationVerificationChallenge.id)).where(
            NotificationVerificationChallenge.user_id == actor.id,
            NotificationVerificationChallenge.channel == channel,
            NotificationVerificationChallenge.created_at >= since,
        )
    )
    if (count or 0) >= MAX_REQUESTS_PER_WINDOW:
        raise HTTPException(status_code=429, detail="Too many verification requests. Please try again later.")


@router.post("/email/request")
async def request_email_verification(db: Annotated[AsyncSession, Depends(get_db)],
                                     actor: Annotated[User, Depends(get_current_user)]):
    if not settings.smtp_host or not settings.email_from:
        raise HTTPException(status_code=503, detail="Email verification is not configured")
    await _enforce_request_limit(db, actor, "email")
    token = create_verification_token()
    challenge = NotificationVerificationChallenge(
        user_id=actor.id, channel="email", token_hash=token_digest(token),
        expires_at=challenge_expiry(),
    )
    db.add(challenge)
    await db.flush()
    try:
        await SMTPEmailProvider().send(
            actor.email, "WEBNEXA email verification",
            f"Verification token: {token}\n\nUse this token at the authenticated verification endpoint. It expires soon and can be used once.",
        )
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=503, detail="Verification email could not be sent")
    await db.commit()
    return {"status": "sent", "expires_in_minutes": settings.notification_verification_minutes}


@router.post("/email/confirm")
async def confirm_email_verification(payload: dict[str, str],
                                     db: Annotated[AsyncSession, Depends(get_db)],
                                     actor: Annotated[User, Depends(get_current_user)]):
    token = payload.get("token", "")
    if not token or len(token) > 200:
        raise HTTPException(status_code=400, detail="Invalid verification token")
    digest = token_digest(token)
    challenge = await db.scalar(select(NotificationVerificationChallenge).where(
        NotificationVerificationChallenge.user_id == actor.id,
        NotificationVerificationChallenge.channel == "email",
        NotificationVerificationChallenge.token_hash == digest,
        NotificationVerificationChallenge.consumed_at.is_(None),
        NotificationVerificationChallenge.expires_at > datetime.now(timezone.utc),
    ).with_for_update())
    if challenge is None:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")
    now = datetime.now(timezone.utc)
    challenge.consumed_at = now
    actor.email_verified_at = now
    await db.commit()
    return {"status": "verified", "channel": "email"}


@router.post("/telegram/request")
async def request_telegram_verification(db: Annotated[AsyncSession, Depends(get_db)],
                                        actor: Annotated[User, Depends(get_current_user)]):
    if not settings.telegram_bot_username:
        raise HTTPException(status_code=503, detail="Telegram bot username is not configured")
    await _enforce_request_limit(db, actor, "telegram")
    token = create_verification_token()
    db.add(NotificationVerificationChallenge(
        user_id=actor.id, channel="telegram", token_hash=token_digest(token),
        expires_at=challenge_expiry(),
    ))
    await db.commit()
    return {
        "status": "pending",
        "start_parameter": token,
        "bot_url": f"https://t.me/{settings.telegram_bot_username}?start={token}",
        "expires_in_minutes": settings.notification_verification_minutes,
    }


@router.post("/telegram/webhook")
async def telegram_verification_webhook(
    payload: dict[str, Any],
    db: Annotated[AsyncSession, Depends(get_db)],
    secret: Annotated[str | None, Header(alias="X-Telegram-Bot-Api-Secret-Token")] = None,
):
    expected = settings.telegram_webhook_secret
    if not expected or not secret or not hmac.compare_digest(secret, expected):
        raise HTTPException(status_code=401, detail="Unauthorized webhook")
    message = payload.get("message") or {}
    text = message.get("text") or ""
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    if not isinstance(text, str) or not text.startswith("/start ") or chat_id is None:
        return {"ok": True}
    token = text.split(maxsplit=1)[1].strip()
    if not token or len(token) > 200:
        return {"ok": True}
    challenge = await db.scalar(select(NotificationVerificationChallenge).where(
        NotificationVerificationChallenge.channel == "telegram",
        NotificationVerificationChallenge.token_hash == token_digest(token),
        NotificationVerificationChallenge.consumed_at.is_(None),
        NotificationVerificationChallenge.expires_at > datetime.now(timezone.utc),
    ).with_for_update())
    if challenge is None:
        return {"ok": True}
    user = await db.get(User, challenge.user_id)
    if user is None or not user.is_active:
        challenge.consumed_at = datetime.now(timezone.utc)
        await db.commit()
        return {"ok": True}
    now = datetime.now(timezone.utc)
    user.telegram_chat_id = str(chat_id)
    user.telegram_verified_at = now
    challenge.consumed_at = now
    await db.commit()
    return {"ok": True}
