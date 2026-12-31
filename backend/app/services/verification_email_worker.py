"""Dedicated process entrypoint for verification email outbox delivery."""
import asyncio
import logging

from app.core.config import settings
from app.services.verification_outbox import process_verification_email_batch
from app.services.worker_runtime import run_worker_loop


async def run_worker() -> None:
    await run_worker_loop(
        "Verification email worker",
        lambda: process_verification_email_batch(settings.verification_email_worker_batch_size),
        poll_seconds=settings.verification_email_worker_poll_seconds,
    )


if __name__ == "__main__":
    logging.basicConfig(level=settings.log_level)
    asyncio.run(run_worker())
