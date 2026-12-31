"""Shared lifecycle for independently invoked background worker processes."""
import asyncio
import logging
from collections.abc import Awaitable, Callable

from app.core.config import settings

logger = logging.getLogger("webnexa.worker_runtime")


async def run_worker_loop(
    worker_name: str,
    process_batch: Callable[[], Awaitable[dict[str, int]]],
) -> None:
    """Run one workload continuously with the existing global poll interval."""
    logger.info("%s started", worker_name)
    while True:
        try:
            counts = await process_batch()
            if counts:
                logger.info("%s batch: %s", worker_name, counts)
        except asyncio.CancelledError:
            logger.info("%s stopping", worker_name)
            raise
        except Exception:
            logger.exception("%s batch failed", worker_name)
        await asyncio.sleep(settings.notification_worker_poll_seconds)
