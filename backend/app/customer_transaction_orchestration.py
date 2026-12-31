"""Phase 26: transactional-outbox orchestration for customer ledger events.

The source document and outbox event are committed in one local DB transaction.
A worker later delivers the event to the operational-posting API using the
stable idempotency key. This avoids a remote HTTP call inside the DB transaction.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Mapping, Protocol


class OutboxRepository(Protocol):
    def add(self, event: "OutboxEvent") -> None: ...
    def get_by_key(self, idempotency_key: str) -> "OutboxEvent | None": ...
    def claim_pending(self, *, limit: int) -> list["OutboxEvent"]: ...
    def mark_delivered(self, event_id: str, response: Mapping[str, Any]) -> None: ...
    def mark_failed(self, event_id: str, error: str, *, retry_after: datetime) -> None: ...


@dataclass(frozen=True)
class OutboxEvent:
    event_id: str
    idempotency_key: str
    event_type: str
    payload: Mapping[str, Any]
    status: str = "pending"
    attempts: int = 0


def customer_event_key(payload: Mapping[str, Any]) -> str:
    required = ("source_type", "source_id", "event_type", "event_version")
    if any(payload.get(k) in (None, "") for k in required):
        raise ValueError("Customer posting payload lacks stable source/event identity")
    return f"{payload['source_type']}:{payload['source_id']}:{payload['event_type']}:v{payload['event_version']}"


def enqueue_customer_posting(*, payload: Mapping[str, Any], event_id: str,
                             repository: OutboxRepository,
                             save_source: Callable[[], None]) -> OutboxEvent:
    """Persist source mutation and outbox event within caller's DB transaction.

    Caller MUST invoke this inside one database transaction and roll back both
    source mutation and outbox insert if either operation fails.
    """
    if not event_id.strip():
        raise ValueError("event_id is required")
    key = customer_event_key(payload)
    existing = repository.get_by_key(key)
    if existing is not None:
        return existing
    save_source()
    event = OutboxEvent(event_id=event_id, idempotency_key=key,
                        event_type=str(payload["event_type"]), payload=dict(payload))
    repository.add(event)
    return event


def dispatch_pending_customer_events(*, repository: OutboxRepository,
                                     post: Callable[[Mapping[str, Any], str], Mapping[str, Any]],
                                     limit: int = 50,
                                     now: datetime | None = None) -> dict[str, int]:
    """Deliver pending events; remote retries are safe only if API honors key."""
    if limit < 1 or limit > 500:
        raise ValueError("limit must be between 1 and 500")
    current = now or datetime.now(timezone.utc)
    delivered = failed = 0
    for event in repository.claim_pending(limit=limit):
        try:
            response = post(event.payload, event.idempotency_key)
            if not isinstance(response, Mapping) or not (
                response.get("id") is not None or response.get("journal_entry_id") is not None
            ):
                raise RuntimeError("Posting API response has no posting identifier")
            repository.mark_delivered(event.event_id, response)
            delivered += 1
        except Exception as exc:
            # Bounded exponential retry schedule; repository persists attempts.
            attempt = max(1, event.attempts + 1)
            delay_seconds = min(3600, 2 ** min(attempt, 12))
            repository.mark_failed(event.event_id, str(exc)[:500],
                                   retry_after=current.replace(microsecond=0) +
                                   __import__("datetime").timedelta(seconds=delay_seconds))
            failed += 1
    return {"delivered": delivered, "failed": failed}


def outbox_schema_sql() -> str:
    """Portable PostgreSQL DDL; apply through reviewed migration tooling."""
    return """CREATE TABLE IF NOT EXISTS customer_ledger_outbox (
    event_id VARCHAR(64) PRIMARY KEY,
    idempotency_key VARCHAR(200) NOT NULL UNIQUE,
    event_type VARCHAR(80) NOT NULL,
    payload JSONB NOT NULL,
    status VARCHAR(16) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'processing', 'delivered', 'failed')),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    last_error VARCHAR(500),
    retry_after TIMESTAMPTZ,
    response JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    delivered_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_customer_ledger_outbox_pending
    ON customer_ledger_outbox (retry_after, created_at)
    WHERE status IN ('pending', 'failed');"""
