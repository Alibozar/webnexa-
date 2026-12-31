"""Dedicated process entrypoint for verification email outbox delivery."""
import asyncio
import logging

from app.core.config import settings
from app.services.verification_outbox import process_verification_email_batch
from app.services.worker_runtime import run_worker_loop


async def run_worker() -> None:
    await run_worker_loop("Verification email worker", process_verification_email_batch)


if __name__ == "__main__":
    logging.basicConfig(level=settings.log_level)
    asyncio.run(run_worker())
