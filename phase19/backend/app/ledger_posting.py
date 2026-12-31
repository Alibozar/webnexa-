"""Deterministic double-entry mappings for operational finance events (Phase 19)."""
from datetime import date
from .ledger import validate_journal_lines


def _validate_accounts(debit_account_id: int, credit_account_id: int, amount: int) -> None:
    if debit_account_id <= 0 or credit_account_id <= 0:
        raise ValueError("Ledger account IDs must be positive")
    if debit_account_id == credit_account_id:
        raise ValueError("Debit and credit accounts must be different")
    if amount <= 0:
        raise ValueError("Posting amount must be positive")


def build_posting_lines(*, debit_account_id: int, credit_account_id: int, amount: int,
                        currency: str = "UZS", description: str = "") -> list[dict]:
    _validate_accounts(debit_account_id, credit_account_id, amount)
    if currency not in {"UZS", "USD", "EUR"}:
        raise ValueError("Unsupported currency")
    lines = [
        {"account_id": debit_account_id, "description": description, "debit": amount, "credit": 0, "currency": currency},
        {"account_id": credit_account_id, "description": description, "debit": 0, "credit": amount, "currency": currency},
    ]
    validate_journal_lines(lines)
    return lines


def supplier_bill_posting(*, expense_account_id: int, accounts_payable_account_id: int,
                          amount: int, currency: str = "UZS") -> list[dict]:
    return build_posting_lines(debit_account_id=expense_account_id, credit_account_id=accounts_payable_account_id,
                               amount=amount, currency=currency, description="Supplier bill recognition")


def supplier_payment_posting(*, accounts_payable_account_id: int, cash_account_id: int,
                             amount: int, currency: str = "UZS") -> list[dict]:
    return build_posting_lines(debit_account_id=accounts_payable_account_id, credit_account_id=cash_account_id,
                               amount=amount, currency=currency, description="Supplier bill payment")


def customer_invoice_posting(*, accounts_receivable_account_id: int, revenue_account_id: int,
                             amount: int, currency: str = "UZS") -> list[dict]:
    return build_posting_lines(debit_account_id=accounts_receivable_account_id, credit_account_id=revenue_account_id,
                               amount=amount, currency=currency, description="Customer invoice recognition")


def customer_receipt_posting(*, cash_account_id: int, accounts_receivable_account_id: int,
                             amount: int, currency: str = "UZS") -> list[dict]:
    return build_posting_lines(debit_account_id=cash_account_id, credit_account_id=accounts_receivable_account_id,
                               amount=amount, currency=currency, description="Customer payment received")


def build_journal_draft(*, entry_number: str, entry_date: str, description: str,
                        created_by: str, lines: list[dict], currency: str = "UZS") -> dict:
    try:
        date.fromisoformat(entry_date)
    except (TypeError, ValueError) as exc:
        raise ValueError("entry_date must use YYYY-MM-DD") from exc
    if not entry_number.strip() or not description.strip() or not created_by.strip():
        raise ValueError("entry_number, description and created_by are required")
    if currency not in {"UZS", "USD", "EUR"}:
        raise ValueError("Unsupported currency")
    debit, credit = validate_journal_lines(lines)
    normalized = []
    for line in lines:
        if line.get("currency", currency) != currency:
            raise ValueError("All journal lines must use the journal currency")
        normalized.append({**line, "currency": currency})
    return {"entry_number": entry_number, "entry_date": entry_date, "description": description,
            "created_by": created_by, "currency": currency, "status": "draft", "lines": normalized,
            "total_debit": debit, "total_credit": credit}
