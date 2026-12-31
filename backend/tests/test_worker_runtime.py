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


@pytest.mark.asyncio
async def test_worker_runtime_fails_startup_when_database_is_not_ready(monkeypatch, tmp_path):
    health_file = tmp_path / "worker-health"

    async def unavailable_database():
        raise ConnectionError("database unavailable")

    monkeypatch.setattr(runtime, "_check_database_readiness", unavailable_database)
    monkeypatch.setattr(runtime, "HEALTH_FILE", health_file)

    async def unused_batch():
        raise AssertionError("batch must not run before database readiness")

    with pytest.raises(ConnectionError, match="database unavailable"):
        await runtime.run_worker_loop("test worker", unused_batch)

    assert not health_file.exists()


@pytest.mark.asyncio
async def test_worker_runtime_recovers_after_transient_batch_failure(monkeypatch, tmp_path):
    health_file = tmp_path / "worker-health"
    calls = 0
    heartbeats = 0

    async def ready():
        return None

    def heartbeat():
        nonlocal heartbeats
        heartbeats += 1
        health_file.write_text(str(heartbeats))

    async def no_wait(_seconds):
        return None

    async def batch():
        nonlocal calls
        calls += 1
        if calls == 1:
            raise RuntimeError("temporary failure")
        raise asyncio.CancelledError

    monkeypatch.setattr(runtime, "_check_database_readiness", ready)
    monkeypatch.setattr(runtime, "_write_heartbeat", heartbeat)
    monkeypatch.setattr(runtime, "HEALTH_FILE", health_file)
    monkeypatch.setattr(runtime.asyncio, "sleep", no_wait)

    with pytest.raises(asyncio.CancelledError):
        await runtime.run_worker_loop("test worker", batch, poll_seconds=0.25)

    assert calls == 2
    assert heartbeats == 1
    assert not health_file.exists()
