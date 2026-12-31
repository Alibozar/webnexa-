import asyncio

import pytest

import app.services.worker_runtime as runtime


@pytest.mark.asyncio
async def test_worker_runtime_propagates_cancellation_and_cleans_up(monkeypatch, tmp_path):
    health_file = tmp_path / "worker-health"
    readiness_calls = []

    async def ready():
        readiness_calls.append(True)

    monkeypatch.setattr(runtime, "_check_database_readiness", ready)
    monkeypatch.setattr(runtime, "HEALTH_FILE", health_file)
    monkeypatch.setattr(runtime, "_write_heartbeat", lambda: health_file.write_text("ok"))

    async def cancelled_batch():
        raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        await runtime.run_worker_loop("test worker", cancelled_batch)

    assert readiness_calls == [True]
    assert not health_file.exists()
