"""Pure validation and balance helpers for Phase 18 payables API."""
from datetime import date


def validate_iso_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Date must use YYYY-MM-DD format") from exc


def outstanding(total: int, payments: list[int]) -> int:
    if total <= 0 or any(p <= 0 for p in payments):
        raise ValueError("Amounts must be positive")
    remaining = total - sum(payments)
    if remaining < 0:
        raise ValueError("Payments exceed bill amount")
    return remaining


def bill_status(total: int, payments: list[int]) -> str:
    remaining = outstanding(total, payments)
    return "paid" if remaining == 0 else ("partially_paid" if payments else "open")
