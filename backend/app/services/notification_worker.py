"""Lease-based notification worker; provider I/O runs outside DB transactions."""
import asyncio
import logging
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import func, or_, select
from app.core.config import settings
from app.db import SessionLocal
from app.models.notifications import Notification
from app.models.notification_delivery_attempt import NotificationDeliveryAttempt
from app.models.notification_preferences import NotificationPreference
from app.models.user import User
from app.services.message_providers import SMTPEmailProvider, TelegramBotProvider
from app.services.verification_outbox import process_verification_email_batch
from app.services.project_event_dispatcher import process_project_event_batch

logger = logging.getLogger("webnexa.notification_worker")
MAX_ATTEMPTS = 5
LEASE_SECONDS = 120


async def _claim_notification():
    async with SessionLocal() as db:
        now = datetime.now(timezone.utc)
        item = await db.scalar(
            select(Notification)
            .where(
                Notification.channel.in_({"email", "telegram"}),
                Notification.status.in_({"queued", "retry"}),
                or_(Notification.next_attempt_at.is_(None), Notification.next_attempt_at <= now),
                or_(Notification.claimed_until.is_(None), Notification.claimed_until <= now),
            )
            .order_by(Notification.created_at.asc())
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if item is None:
            return None
        token = uuid.uuid4()
        item.claim_token = token
        item.claimed_until = now + timedelta(seconds=LEASE_SECONDS)
        payload = (item.id, token, item.recipient_id, item.channel, item.title, item.message)
        await db.commit()
        return payload


async def _complete_notification(notification_id, token, *, status, error_type=None):
    async with SessionLocal() as db:
        item = await db.scalar(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.claim_token == token,
            ).with_for_update()
        )
        if item is None:
            return "claim_lost"
        now = datetime.now(timezone.utc)
        item.claim_token = None
        item.claimed_until = None
        if status == "delivered":
            item.status = "delivered"
            item.delivered_at = now
            item.last_error = None
        elif status == "skipped":
            item.status = "skipped"
            item.last_error = error_type or "Recipient or notification preferences unavailable"
        else:
            item.attempts += 1
            item.last_error = (error_type or "DeliveryError")[:1000]
            if item.attempts >= MAX_ATTEMPTS:
                item.status = "dead_letter"
                item.next_attempt_at = None
            else:
                item.status = "retry"
                item.next_attempt_at = now + timedelta(
                    seconds=min(3600, 30 * 2 ** (item.attempts - 1))
                )
        await db.commit()
        return item.status


async def _create_delivery_attempt(notification_id, channel):
    """Persist an attempt before invoking an external provider."""
    async with SessionLocal() as db:
        item = await db.get(Notification, notification_id)
        if item is None:
            return None
        attempt = NotificationDeliveryAttempt(
            notification_id=notification_id,
            attempt_number=await db.scalar(
    select(
        func.coalesce(
            func.max(NotificationDeliveryAttempt.attempt_number), 0
        ) + 1,
    ).where(
        NotificationDeliveryAttempt.notification_id == notification_id
    )
),
            channel=channel,
            provider="smtp" if channel == "email" else "telegram",
            status="started",
            correlation_id=str(uuid.uuid4()),
        )
        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)
        return attempt.id


async def _update_delivery_attempt(attempt_id, *, status, error_code=None,
                                   provider_accepted=False, completed=False):
    async with SessionLocal() as db:
        attempt = await db.get(NotificationDeliveryAttempt, attempt_id)
        if attempt is None:
            return False
        attempt.status = status
        if error_code:
            attempt.sanitized_error_code = error_code[:80]
        now = datetime.now(timezone.utc)
        if provider_accepted:
            attempt.provider_accepted_at = now
        if completed:
            attempt.completed_at = now
        await db.commit()
        return True


async def _deliver_claim(claim):
    notification_id, token, recipient_id, channel, title, message = claim
    attempt_id = None
    provider_accepted = False
    try:
        async with SessionLocal() as db:
            recipient = await db.get(User, recipient_id)
            preference = await db.scalar(
                select(NotificationPreference).where(
                    NotificationPreference.user_id == recipient_id
                )
            )
            if recipient is None or not recipient.is_active or preference is None:
                return await _complete_notification(notification_id, token, status="skipped")
            if channel == "email":
                if not preference.email_opt_in or recipient.email_verified_at is None:
                    return await _complete_notification(
                        notification_id, token, status="skipped",
                        error_type="Email consent or verified address missing",
                    )
                destination = recipient.email
            elif channel == "telegram":
                if (not preference.telegram_opt_in or not recipient.telegram_chat_id
                        or recipient.telegram_verified_at is None):
                    return await _complete_notification(
                        notification_id, token, status="skipped",
                        error_type="Telegram consent or verified chat missing",
                    )
                destination = recipient.telegram_chat_id
            else:
                return await _complete_notification(
                    notification_id, token, status="skipped",
                    error_type="Unsupported notification channel",
                )

        attempt_id = await _create_delivery_attempt(notification_id, channel)
        if attempt_id is None:
            return "claim_lost"
        if channel == "email":
            await SMTPEmailProvider().send(destination, title, message)
        else:
            await TelegramBotProvider().send(destination, title, message)

        provider_accepted = True
        await _update_delivery_attempt(
            attempt_id, status="provider_accepted", provider_accepted=True
        )
        outcome = await _complete_notification(notification_id, token, status="delivered")
        await _update_delivery_attempt(
            attempt_id,
            status="delivered" if outcome == "delivered" else "ambiguous",
            completed=True,
        )
        return outcome
    except Exception as exc:
        logger.warning("Notification provider/delivery completion failed: %s", type(exc).__name__)
        if attempt_id is not None:
            # A timeout or crash around provider I/O may leave remote acceptance unknown.
            await _update_delivery_attempt(
                attempt_id,
                status="ambiguous" if provider_accepted or type(exc).__name__ not in {
                    "ProviderNotConfigured", "ValueError"
                } else "failed",
                error_code=type(exc).__name__,
                completed=True,
            )
        return await _complete_notification(
            notification_id, token, status="retry", error_type=type(exc).__name__
        )


async def process_notification_batch(batch_size: int | None = None) -> dict[str, int]:
    size = settings.notification_worker_batch_size if batch_size is None else batch_size
    if size < 1 or size > 500:
        raise ValueError("batch_size must be between 1 and 500")
    counts: dict[str, int] = {}
    for _ in range(size):
        claim = await _claim_notification()
        if claim is None:
            break
        outcome = await _deliver_claim(claim)
        counts[outcome] = counts.get(outcome, 0) + 1
        if outcome == "dead_letter":
            logger.error("Notification moved to dead-letter: notification_id=%s", claim[0])
        elif outcome == "retry":
            logger.warning("Notification scheduled for retry: notification_id=%s", claim[0])
        elif outcome == "claim_lost":
            logger.warning("Notification claim lost before completion: notification_id=%s", claim[0])
    return counts


async def run_worker() -> None:
    logger.info("Notification worker started")
    while True:
        try:
            counts = await process_notification_batch()
            project_event_counts = await process_project_event_batch()
            verification_counts = await process_verification_email_batch()
            if counts or verification_counts or project_event_counts:
                logger.info(
                    "Notification batch: %s; project event batch: %s; verification email batch: %s",
                    counts, project_event_counts, verification_counts,
                )
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Notification worker batch failed")
        await asyncio.sleep(settings.notification_worker_poll_seconds)


if __name__ == "__main__":
    logging.basicConfig(level=settings.log_level)
    asyncio.run(run_worker())
