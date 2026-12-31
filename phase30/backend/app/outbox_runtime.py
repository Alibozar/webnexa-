"""Long-running async runtime for the Phase 28 outbox worker."""
import asyncio
import logging
from dataclasses import dataclass
from typing import Awaitable, Callable, Any
logger = logging.getLogger(__name__)
@dataclass(frozen=True)
class RuntimeConfig:
    poll_interval_seconds: float = 2.0
    idle_backoff_max_seconds: float = 30.0
    def validate(self) -> None:
        if self.poll_interval_seconds <= 0: raise ValueError("poll_interval_seconds must be positive")
        if self.idle_backoff_max_seconds < self.poll_interval_seconds: raise ValueError("idle_backoff_max_seconds must be >= poll interval")
class OutboxRuntime:
    """Runs worker ticks until stop() is requested."""
    def __init__(self, worker: Any, *, config: RuntimeConfig | None = None, sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep):
        self.worker, self.config, self._sleep = worker, config or RuntimeConfig(), sleep
        self.config.validate()
        self._stop_event, self._task = asyncio.Event(), None
    @property
    def running(self) -> bool: return self._task is not None and not self._task.done()
    async def run(self) -> None:
        delay = self.config.poll_interval_seconds
        while not self._stop_event.is_set():
            try:
                result = await self.worker.run_once()
                if result.get("claimed", 0) > 0 or result.get("recovered", 0) > 0: delay = self.config.poll_interval_seconds
                else: delay = min(self.config.idle_backoff_max_seconds, max(self.config.poll_interval_seconds, delay * 1.5))
            except asyncio.CancelledError: raise
            except Exception:
                logger.exception("Outbox worker tick failed")
                delay = min(self.config.idle_backoff_max_seconds, max(self.config.poll_interval_seconds, delay * 2))
            try: await asyncio.wait_for(self._stop_event.wait(), timeout=delay)
            except asyncio.TimeoutError: pass
    def start(self) -> asyncio.Task:
        if self.running: raise RuntimeError("Outbox runtime is already running")
        self._stop_event.clear()
        self._task = asyncio.create_task(self.run(), name="webnexa-outbox-runtime")
        return self._task
    async def stop(self) -> None:
        self._stop_event.set()
        if self._task is not None:
            await self._task
            self._task = None
