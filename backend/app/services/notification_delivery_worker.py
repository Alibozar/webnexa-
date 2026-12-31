"""Dedicated process entrypoint for email and Telegram notifications."""
import asyncio
import logging

from app.core.config import settings
from app.services.notification_worker import process_notification_batch
from app.services.worker_runtime import run_worker_loop


async def run_worker() -> None:
    await run_worker_loop("Notification delivery worker", process_notification_batch)


if __name__ == "__main__":
    logging.basicConfig(level=settings.log_level)
    asyncio.run(run_worker())
