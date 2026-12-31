"""Shared lifecycle, database readiness, heartbeat and graceful shutdown for workers."""
import asyncio
import logging
import os
import signal
import time
from collections.abc import Awaitable, Callable
from pathlib import Path

from sqlalchemy import text

from app.core.config import settings
from app.db import engine

logger = logging.getLogger("webnexa.worker_runtime")
HEALTH_FILE = Path(os.getenv("WORKER_HEALTH_FILE", "/tmp/webnexa-worker-health"))


async def _check_database_readiness() -> None:
    """Fail startup until the shared database can execute a trivial query."""
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))


def _write_heartbeat() -> None:
    HEALTH_FILE.write_text(str(time.time()), encoding="ascii")


async def run_worker_loop(
    worker_name: str,
    process_batch: Callable[[], Awaitable[dict[str, int]]],
    poll_seconds: float | None = None,
) -> None:
    """Run one workload; only successful batch cycles refresh its health marker."""
    await _check_database_readiness()
    _write_heartbeat()
    logger.info("%s ready and started", worker_name)
    loop = asyncio.get_running_loop()
    current_task = asyncio.current_task()
    if current_task is None:
        raise RuntimeError("Worker loop must run inside an asyncio task")
    try:
        loop.add_signal_handler(signal.SIGTERM, current_task.cancel)
    except (NotImplementedError, RuntimeError):
        logger.warning("%s could not register SIGTERM handler", worker_name)
    try:
        while True:
            try:
                counts = await process_batch()
                _write_heartbeat()
                if counts:
                    logger.info("%s batch: %s", worker_name, counts)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("%s batch failed", worker_name)
            await asyncio.sleep(settings.notification_worker_poll_seconds if poll_seconds is None else poll_seconds)
    finally:
        try:
            loop.remove_signal_handler(signal.SIGTERM)
        except (NotImplementedError, RuntimeError):
            pass
        HEALTH_FILE.unlink(missing_ok=True)
        logger.info("%s stopped", worker_name)
