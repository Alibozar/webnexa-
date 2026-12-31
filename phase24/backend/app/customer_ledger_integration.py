"""Phase 24: deterministic customer invoice and receipt posting payload builders."""
from datetime import date
from app.ledger_posting import customer_invoice_posting, customer_receipt_posting


def customer_invoice_payload(*, invoice_id: int, invoice_number: str, issued_date: str,
                             amount: int, currency: str, accounts_receivable_account_id: int,
                             revenue_account_id: int) -> dict:
    if invoice_id <= 0 or not invoice_number.strip():
        raise ValueError("A valid customer invoice ID and number are required")
    try:
        date.fromisoformat(issued_date)
    except (TypeError, ValueError) as exc:
        raise ValueError("issued_date must use YYYY-MM-DD") from exc
    lines = customer_invoice_posting(
        accounts_receivable_account_id=accounts_receivable_account_id,
        revenue_account_id=revenue_account_id, amount=amount, currency=currency)
    return {
        "source_type": "customer_invoice", "source_id": str(invoice_id),
        "event_type": "invoice_recognized", "event_version": 1,
        "entry_number": f"CI-{invoice_number}", "entry_date": issued_date,
        "description": f"Customer invoice {invoice_number}", "currency": currency,
        "lines": lines,
    }


def customer_receipt_payload(*, receipt_id: int, invoice_id: int, invoice_number: str,
                             received_date: str, amount: int, currency: str,
                             cash_account_id: int, accounts_receivable_account_id: int) -> dict:
    if receipt_id <= 0 or invoice_id <= 0 or not invoice_number.strip():
        raise ValueError("Valid receipt and customer invoice identifiers are required")
    try:
        date.fromisoformat(received_date)
    except (TypeError, ValueError) as exc:
        raise ValueError("received_date must use YYYY-MM-DD") from exc
    lines = customer_receipt_posting(
        cash_account_id=cash_account_id,
        accounts_receivable_account_id=accounts_receivable_account_id,
        amount=amount, currency=currency)
    return {
        "source_type": "customer_receipt", "source_id": str(receipt_id),
        "event_type": "receipt_recognized", "event_version": 1,
        "entry_number": f"CR-{receipt_id}", "entry_date": received_date,
        "description": f"Receipt for customer invoice {invoice_number}",
        "currency": currency, "lines": lines,
    }
