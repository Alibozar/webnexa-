"""Fail-closed dispatcher for explicitly opted-in, verified notification channels."""
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.notifications import Notification
from app.models.notification_preferences import NotificationPreference
from app.models.user import User
from app.services.message_providers import SMTPEmailProvider, TelegramBotProvider, ProviderNotConfigured

MAX_ATTEMPTS = 5

async def deliver_notification(db: AsyncSession, notification_id, *,
                               email_provider=None, telegram_provider=None) -> str:
    email_provider = email_provider or SMTPEmailProvider()
    telegram_provider = telegram_provider or TelegramBotProvider()
    item = await db.scalar(select(Notification).where(Notification.id == notification_id).with_for_update())
    if item is None:
        return "not_found"
    if item.status == "delivered":
        return "already_delivered"
    if item.status not in {"queued", "retry"}:
        return "not_pending"
    recipient = await db.get(User, item.recipient_id)
    preference = await db.scalar(select(NotificationPreference).where(
        NotificationPreference.user_id == item.recipient_id
    ))
    if recipient is None or not recipient.is_active or preference is None:
        item.status = "skipped"
        item.last_error = "Recipient or notification preferences unavailable"
        await db.commit()
        return "skipped"
    try:
        if item.channel == "email":
            if not preference.email_opt_in or recipient.email_verified_at is None:
                item.status = "skipped"
                item.last_error = "Email consent or verified address missing"
                await db.commit()
                return "skipped"
            result = await email_provider.send(recipient.email, item.title, item.message)
        elif item.channel == "telegram":
            if not preference.telegram_opt_in or not recipient.telegram_chat_id or recipient.telegram_verified_at is None:
                item.status = "skipped"
                item.last_error = "Telegram consent or verified chat missing"
                await db.commit()
                return "skipped"
            result = await telegram_provider.send(recipient.telegram_chat_id, item.title, item.message)
        elif item.channel == "in_app":
            return "in_app_only"
        else:
            item.status = "skipped"
            item.last_error = "Unsupported notification channel"
            await db.commit()
            return "skipped"
        item.status = "delivered"
        item.delivered_at = datetime.now(timezone.utc)
        item.last_error = None
        await db.commit()
        return result
    except Exception as exc:
        item.attempts += 1
        item.last_error = str(exc)[:1000]
        if item.attempts >= MAX_ATTEMPTS:
            item.status = "dead_letter"
            item.next_attempt_at = None
        else:
            item.status = "retry"
            delay_seconds = min(3600, 30 * (2 ** (item.attempts - 1)))
            item.next_attempt_at = datetime.now(timezone.utc) + __import__("datetime").timedelta(seconds=delay_seconds)
        await db.commit()
        return item.status
