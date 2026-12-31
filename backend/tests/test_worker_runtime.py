import asyncio

import pytest

from app.services.worker_runtime import run_worker_loop


@pytest.mark.asyncio
async def test_worker_runtime_propagates_cancellation():
    async def cancelled_batch():
        raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        await run_worker_loop("test worker", cancelled_batch)
