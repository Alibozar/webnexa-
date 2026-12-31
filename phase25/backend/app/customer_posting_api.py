"""Phase 25: submit customer invoice/receipt payloads to the operational posting API.

Transport is injected by the caller so this module does not own credentials,
network policy, retries, or database transactions.
"""
from __future__ import annotations

from typing import Any, Callable, Mapping

from app.customer_ledger_integration import (
    customer_invoice_payload,
    customer_receipt_payload,
)

Transport = Callable[[str, Mapping[str, Any], str], Mapping[str, Any]]


class OperationalPostingError(RuntimeError):
    """Raised when the posting API rejects or cannot confirm a submission."""


def _submit(payload: dict, *, transport: Transport) -> dict:
    if not callable(transport):
        raise TypeError("transport must be callable")
    idempotency_key = (
        f"{payload['source_type']}:{payload['source_id']}:"
        f"{payload['event_type']}:v{payload['event_version']}"
    )
    try:
        response = transport(
            "/api/v1/admin/ledger/operational-postings",
            payload,
            idempotency_key,
        )
    except Exception as exc:
        raise OperationalPostingError("Operational posting API request failed") from exc
    if not isinstance(response, Mapping):
        raise OperationalPostingError("Operational posting API returned an invalid response")
    if response.get("error") or response.get("status") == "error":
        raise OperationalPostingError(str(response.get("message") or "Posting rejected"))
    if response.get("id") is None and response.get("journal_entry_id") is None:
        raise OperationalPostingError("Posting API response lacks a posting identifier")
    return dict(response)


def submit_customer_invoice(*, transport: Transport, **invoice_fields: Any) -> dict:
    """Build and submit an invoice-recognition posting."""
    return _submit(customer_invoice_payload(**invoice_fields), transport=transport)


def submit_customer_receipt(*, transport: Transport, **receipt_fields: Any) -> dict:
    """Build and submit a receipt posting."""
    return _submit(customer_receipt_payload(**receipt_fields), transport=transport)
