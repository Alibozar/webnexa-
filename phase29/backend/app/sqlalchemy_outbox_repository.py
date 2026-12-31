"""Async PostgreSQL outbox repository implementing Phase 28 worker contract.
Caller owns the AsyncSession transaction boundary. Commit claim before network I/O;
commit each delivery/failure state transition independently.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Mapping
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from .customer_ledger_outbox_model import CustomerLedgerOutbox

@dataclass(frozen=True)
class ClaimedEvent:
    event_id: str
    idempotency_key: str
    payload: Mapping[str, Any]
    attempts: int = 0

class SqlAlchemyOutboxRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def claim_pending(self, *, limit: int, lease_until: datetime) -> list[ClaimedEvent]:
        now = datetime.now(timezone.utc)
        stmt = (select(CustomerLedgerOutbox)
            .where(CustomerLedgerOutbox.status.in_(("pending", "failed")))
            .where(or_(CustomerLedgerOutbox.retry_after.is_(None), CustomerLedgerOutbox.retry_after <= now))
            .order_by(CustomerLedgerOutbox.created_at, CustomerLedgerOutbox.event_id)
            .limit(limit).with_for_update(skip_locked=True))
        rows = (await self.session.scalars(stmt)).all()
        claimed = []
        for row in rows:
            row.status = "processing"
            row.attempts += 1
            row.lease_until = lease_until
            claimed.append(ClaimedEvent(row.event_id, row.idempotency_key,
                                        dict(row.payload), row.attempts))
        await self.session.flush()
        return claimed

    async def mark_delivered(self, event_id: str, response: Mapping[str, Any]) -> None:
        row = await self._get(event_id)
        row.status, row.response = "delivered", dict(response)
        row.last_error, row.lease_until = None, None
        row.delivered_at = datetime.now(timezone.utc)
        await self.session.flush()

    async def mark_failed(self, event_id: str, error: str, *, retry_after: datetime,
                          max_attempts: int) -> None:
        row = await self._get(event_id)
        row.last_error = error[:500]
        row.lease_until = None
        if row.attempts >= max_attempts:
            row.status, row.retry_after = "dead_letter", None
        else:
            row.status, row.retry_after = "failed", retry_after
        await self.session.flush()

    async def recover_expired(self, *, now: datetime, max_attempts: int) -> int:
        stmt = (select(CustomerLedgerOutbox)
            .where(CustomerLedgerOutbox.status == "processing")
            .where(CustomerLedgerOutbox.lease_until.is_not(None), CustomerLedgerOutbox.lease_until <= now)
            .with_for_update(skip_locked=True))
        rows = (await self.session.scalars(stmt)).all()
        for row in rows:
            row.lease_until = None
            row.last_error = "Worker lease expired" if not row.last_error else row.last_error[:430] + "; lease expired"
            if row.attempts >= max_attempts:
                row.status, row.retry_after = "dead_letter", None
            else:
                row.status, row.retry_after = "failed", now
        await self.session.flush()
        return len(rows)

    async def _get(self, event_id: str) -> CustomerLedgerOutbox:
        row = await self.session.get(CustomerLedgerOutbox, event_id)
        if row is None:
            raise LookupError(f"Outbox event not found: {event_id}")
        return row
