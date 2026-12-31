"""Phase 20: idempotency, reversal and accounting-period guard helpers.

These pure helpers define safe posting controls. Persistence and transaction-level
uniqueness must be enforced by the calling API/database integration.
"""
from __future__ import annotations
from datetime import date
from hashlib import sha256
import json
from typing import Iterable


def operational_idempotency_key(*, source_type: str, source_id: str,
                                event_type: str, event_version: int = 1) -> str:
    parts = (source_type.strip().lower(), source_id.strip(),
             event_type.strip().lower(), str(event_version))
    if any(not p for p in parts):
        raise ValueError("Source type, source ID and event type are required")
    if event_version < 1:
        raise ValueError("Event version must be positive")
    raw = "|".join(parts).encode("utf-8")
    return sha256(raw).hexdigest()


def assert_period_open(entry_date: str, closed_periods: Iterable[str]) -> str:
    try:
        parsed = date.fromisoformat(entry_date)
    except (TypeError, ValueError) as exc:
        raise ValueError("Entry date must use YYYY-MM-DD") from exc
    period = parsed.strftime("%Y-%m")
    if period in set(closed_periods):
        raise ValueError(f"Accounting period {period} is closed")
    return period


def build_reversal_lines(lines: list[dict]) -> list[dict]:
    """Create exact opposite lines; does not mutate or post the original entry."""
    if len(lines) < 2:
        raise ValueError("At least two original journal lines are required")
    reversed_lines = []
    for line in lines:
        debit, credit = int(line.get("debit", 0)), int(line.get("credit", 0))
        if debit < 0 or credit < 0 or (debit > 0) == (credit > 0):
            raise ValueError("Original lines must have exactly one positive side")
        reversed_lines.append({**line, "debit": credit, "credit": debit})
    total_debit = sum(x["debit"] for x in reversed_lines)
    total_credit = sum(x["credit"] for x in reversed_lines)
    if total_debit <= 0 or total_debit != total_credit:
        raise ValueError("Original journal must be balanced before reversal")
    return reversed_lines


def canonical_payload_fingerprint(payload: dict) -> str:
    """Stable digest to detect same idempotency key reused with changed content."""
    try:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False, default=str)
    except (TypeError, ValueError) as exc:
        raise ValueError("Payload cannot be canonicalized") from exc
    return sha256(canonical.encode("utf-8")).hexdigest()


def assert_idempotency_reuse(*, stored_fingerprint: str,
                             incoming_fingerprint: str) -> None:
    if stored_fingerprint != incoming_fingerprint:
        raise ValueError("Idempotency key was already used with a different payload")
