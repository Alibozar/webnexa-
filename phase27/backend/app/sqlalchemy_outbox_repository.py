"""Async SQLAlchemy repository for customer ledger outbox events."""
from datetime import datetime, timezone
from typing import Any, Mapping
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .customer_ledger_outbox_model import CustomerLedgerOutbox
from .customer_transaction_orchestration import OutboxEvent

class SqlAlchemyOutboxRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, event: OutboxEvent) -> None:
        self.session.add(CustomerLedgerOutbox(event_id=event.event_id,
            idempotency_key=event.idempotency_key, event_type=event.event_type,
            payload=dict(event.payload), status=event.status, attempts=event.attempts))
        await self.session.flush()

    async def get_by_key(self, idempotency_key: str) -> OutboxEvent | None:
        row = await self.session.scalar(select(CustomerLedgerOutbox).where(
            CustomerLedgerOutbox.idempotency_key == idempotency_key))
        return self._to_event(row) if row else None

    async def claim_pending(self, *, limit: int) -> list[OutboxEvent]:
        now = datetime.now(timezone.utc)
        rows = (await self.session.scalars(select(CustomerLedgerOutbox)
            .where(CustomerLedgerOutbox.status.in_(("pending", "failed")))
            .where((CustomerLedgerOutbox.retry_after.is_(None)) |
                   (CustomerLedgerOutbox.retry_after <= now))
            .order_by(CustomerLedgerOutbox.created_at).limit(limit)
            .with_for_update(skip_locked=True))).all()
        events = []
        for row in rows:
            row.status = "processing"
            row.attempts += 1
            events.append(self._to_event(row))
        await self.session.flush()
        return events

    async def mark_delivered(self, event_id: str, response: Mapping[str, Any]) -> None:
        row = await self.session.get(CustomerLedgerOutbox, event_id)
        if row is None: raise LookupError(f"Outbox event not found: {event_id}")
        row.status = "delivered"
        row.response = dict(response)
        row.last_error = None
        row.delivered_at = datetime.now(timezone.utc)
        await self.session.flush()

    async def mark_failed(self, event_id: str, error: str, *, retry_after: datetime) -> None:
        row = await self.session.get(CustomerLedgerOutbox, event_id)
        if row is None: raise LookupError(f"Outbox event not found: {event_id}")
        row.status = "failed"
        row.last_error = error[:500]
        row.retry_after = retry_after
        await self.session.flush()

    @staticmethod
    def _to_event(row: CustomerLedgerOutbox) -> OutboxEvent:
        return OutboxEvent(row.event_id, row.idempotency_key, row.event_type,
                           dict(row.payload), row.status, row.attempts)
