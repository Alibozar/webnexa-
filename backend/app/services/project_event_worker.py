"""Dedicated process entrypoint for project-event outbox dispatch."""
import asyncio
import logging

from app.core.config import settings
from app.services.project_event_dispatcher import process_project_event_batch
from app.services.worker_runtime import run_worker_loop


async def run_worker() -> None:
    await run_worker_loop("Project event worker", process_project_event_batch)


if __name__ == "__main__":
    logging.basicConfig(level=settings.log_level)
    asyncio.run(run_worker())
