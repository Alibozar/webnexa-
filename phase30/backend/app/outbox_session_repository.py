"""Session-per-operation adapter for the Phase 28 worker repository."""
from typing import Any, Mapping, Callable
from datetime import datetime
from .sqlalchemy_outbox_repository import SqlAlchemyOutboxRepository
class SessionScopedOutboxRepository:
    """Creates a fresh AsyncSession per operation; commits claim before network I/O."""
    def __init__(self, session_factory: Callable[[], Any]): self._session_factory = session_factory
    async def claim_pending(self, *, limit: int, lease_until: datetime):
        async with self._session_factory() as session:
            async with session.begin(): result = await SqlAlchemyOutboxRepository(session).claim_pending(limit=limit, lease_until=lease_until)
            return result
    async def recover_expired(self, *, now: datetime, max_attempts: int) -> int:
        async with self._session_factory() as session:
            async with session.begin(): return await SqlAlchemyOutboxRepository(session).recover_expired(now=now, max_attempts=max_attempts)
    async def mark_delivered(self, event_id: str, response: Mapping[str, Any]) -> None:
        async with self._session_factory() as session:
            async with session.begin(): await SqlAlchemyOutboxRepository(session).mark_delivered(event_id, response)
    async def mark_failed(self, event_id: str, error: str, *, retry_after: datetime, max_attempts: int) -> None:
        async with self._session_factory() as session:
            async with session.begin(): await SqlAlchemyOutboxRepository(session).mark_failed(event_id, error, retry_after=retry_after, max_attempts=max_attempts)
