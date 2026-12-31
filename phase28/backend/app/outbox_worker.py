"""Phase 28: resilient outbox worker orchestration with lease recovery."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Mapping, Protocol

@dataclass(frozen=True)
class ClaimedEvent:
    event_id: str
    idempotency_key: str
    payload: Mapping[str, Any]
    attempts: int = 0

class WorkerRepository(Protocol):
    async def claim_pending(self, *, limit: int, lease_until: datetime) -> list[ClaimedEvent]: ...
    async def mark_delivered(self, event_id: str, response: Mapping[str, Any]) -> None: ...
    async def mark_failed(self, event_id: str, error: str, *, retry_after: datetime, max_attempts: int) -> None: ...
    async def recover_expired(self, *, now: datetime, max_attempts: int) -> int: ...

@dataclass(frozen=True)
class WorkerConfig:
    batch_size: int = 50
    max_attempts: int = 12
    lease_seconds: int = 120
    base_retry_seconds: int = 2
    max_retry_seconds: int = 3600
    def validate(self):
        if not 1 <= self.batch_size <= 500: raise ValueError("batch_size must be between 1 and 500")
        if self.max_attempts < 1 or self.lease_seconds < 5: raise ValueError("invalid attempts/lease")
        if self.base_retry_seconds < 1 or self.max_retry_seconds < self.base_retry_seconds: raise ValueError("invalid retry bounds")

def retry_delay(attempt: int, *, base_seconds: int = 2, max_seconds: int = 3600) -> int:
    if attempt < 1: raise ValueError("attempt must be >= 1")
    return min(max_seconds, base_seconds * (2 ** min(attempt - 1, 20)))

async def _maybe_await(value):
    if hasattr(value, "__await__"): return await value
    return value

class OutboxWorker:
    def __init__(self, *, repository: WorkerRepository, post: Callable[[Mapping[str, Any], str], Any],
                 config: WorkerConfig | None = None, clock: Callable[[], datetime] | None = None):
        self.repository, self.post = repository, post
        self.config = config or WorkerConfig()
        self.config.validate()
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    async def run_once(self) -> dict[str, int]:
        now = self.clock()
        recovered = await self.repository.recover_expired(now=now, max_attempts=self.config.max_attempts)
        events = await self.repository.claim_pending(limit=self.config.batch_size,
            lease_until=now + timedelta(seconds=self.config.lease_seconds))
        delivered = failed = dead = 0
        for event in events:
            try:
                response = await _maybe_await(self.post(event.payload, event.idempotency_key))
                if not isinstance(response, Mapping) or not (response.get("id") is not None or response.get("journal_entry_id") is not None):
                    raise RuntimeError("Posting API response has no posting identifier")
                await self.repository.mark_delivered(event.event_id, response)
                delivered += 1
            except Exception as exc:
                attempt = event.attempts + 1
                delay = retry_delay(attempt, base_seconds=self.config.base_retry_seconds,
                                    max_seconds=self.config.max_retry_seconds)
                await self.repository.mark_failed(event.event_id, str(exc)[:500],
                    retry_after=now + timedelta(seconds=delay), max_attempts=self.config.max_attempts)
                failed += 1
                if attempt >= self.config.max_attempts: dead += 1
        return {"claimed":len(events),"delivered":delivered,"failed":failed,
                "dead_lettered":dead,"recovered":recovered}
