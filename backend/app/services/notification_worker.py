"""Database-backed notification worker using PostgreSQL SKIP LOCKED."""
import asyncio
import logging
from datetime import datetime, timezone
from app.core.config import settings
from app.db import SessionLocal
from app.models.notifications import Notification
from app.services.notification_delivery import deliver_notification
from sqlalchemy import or_, select

logger = logging.getLogger("webnexa.notification_worker")

async def process_notification_batch(batch_size: int | None = None) -> dict[str, int]:
    size = batch_size or settings.notification_worker_batch_size
    if size < 1 or size > 500:
        raise ValueError("batch_size must be between 1 and 500")
    counts: dict[str, int] = {}
    async with SessionLocal() as db:
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(Notification.id)
            .where(
                Notification.channel.in_({"email", "telegram"}),
                Notification.status.in_({"queued", "retry"}),
                or_(Notification.next_attempt_at.is_(None), Notification.next_attempt_at <= now),
            )
            .order_by(Notification.created_at.asc())
            .limit(size)
            .with_for_update(skip_locked=True)
        )
        notification_ids = list(result.scalars().all())
        for notification_id in notification_ids:
            try:
                outcome = await deliver_notification(db, notification_id)
                counts[outcome] = counts.get(outcome, 0) + 1
            except Exception:
                logger.exception("Unexpected notification worker failure")
                counts["worker_error"] = counts.get("worker_error", 0) + 1
                await db.rollback()
    return counts

async def run_worker() -> None:
    logger.info("Notification worker started")
    while True:
        try:
            counts = await process_notification_batch()
            if counts:
                logger.info("Notification batch completed: %s", counts)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Notification worker batch failed")
        await asyncio.sleep(settings.notification_worker_poll_seconds)

if __name__ == "__main__":
    logging.basicConfig(level=settings.log_level)
    asyncio.run(run_worker())
