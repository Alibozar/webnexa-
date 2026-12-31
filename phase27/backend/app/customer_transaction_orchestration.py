"""Shared outbox event contract used by the repository adapter."""
from dataclasses import dataclass
from typing import Mapping, Any

@dataclass(frozen=True)
class OutboxEvent:
    event_id: str
    idempotency_key: str
    event_type: str
    payload: Mapping[str, Any]
    status: str = "pending"
    attempts: int = 0
