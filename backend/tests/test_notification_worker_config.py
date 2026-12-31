import pytest
from app.services.notification_worker import process_notification_batch

@pytest.mark.asyncio
async def test_worker_rejects_invalid_batch_size():
    with pytest.raises(ValueError):
        await process_notification_batch(0)

@pytest.mark.asyncio
async def test_worker_rejects_excessive_batch_size():
    with pytest.raises(ValueError):
        await process_notification_batch(501)
