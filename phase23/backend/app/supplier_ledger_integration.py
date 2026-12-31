"""Phase 23: deterministic supplier bill/payment posting payload builders.

These helpers prepare payloads for the authenticated operational-posting API.
They deliberately do not mutate supplier records or commit accounting entries;
that orchestration requires a single transactional application service.
"""
from datetime import date
from .ledger_posting import supplier_bill_posting, supplier_payment_posting


def supplier_bill_payload(*, bill_id: int, bill_number: str, issued_date: str,
                          amount: int, currency: str, expense_account_id: int,
                          accounts_payable_account_id: int) -> dict:
    if bill_id <= 0 or not bill_number.strip():
        raise ValueError("A valid supplier bill ID and number are required")
    date.fromisoformat(issued_date)
    lines = supplier_bill_posting(expense_account_id=expense_account_id,
                                  accounts_payable_account_id=accounts_payable_account_id,
                                  amount=amount, currency=currency)
    return {
        "source_type": "supplier_bill", "source_id": str(bill_id),
        "event_type": "bill_recognized", "event_version": 1,
        "entry_number": f"SB-{bill_number}", "entry_date": issued_date,
        "description": f"Supplier bill {bill_number}", "currency": currency,
        "lines": lines,
    }


def supplier_payment_payload(*, payment_id: int, bill_id: int, bill_number: str,
                             paid_date: str, amount: int, currency: str,
                             accounts_payable_account_id: int,
                             cash_account_id: int) -> dict:
    if payment_id <= 0 or bill_id <= 0 or not bill_number.strip():
        raise ValueError("Valid payment and supplier bill identifiers are required")
    date.fromisoformat(paid_date)
    lines = supplier_payment_posting(accounts_payable_account_id=accounts_payable_account_id,
                                     cash_account_id=cash_account_id,
                                     amount=amount, currency=currency)
    return {
        "source_type": "supplier_bill_payment", "source_id": str(payment_id),
        "event_type": "payment_recognized", "event_version": 1,
        "entry_number": f"SP-{payment_id}", "entry_date": paid_date,
        "description": f"Payment for supplier bill {bill_number}",
        "currency": currency, "lines": lines,
    }
