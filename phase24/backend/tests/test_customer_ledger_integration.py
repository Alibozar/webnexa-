import pytest
from app.customer_ledger_integration import customer_invoice_payload, customer_receipt_payload


def test_customer_invoice_debits_receivable_and_credits_revenue():
    payload = customer_invoice_payload(invoice_id=12, invoice_number="C-12",
        issued_date="2026-12-31", amount=250000, currency="UZS",
        accounts_receivable_account_id=120, revenue_account_id=410)
    assert payload["source_type"] == "customer_invoice"
    assert payload["source_id"] == "12"
    assert payload["lines"][0]["account_id"] == 120
    assert payload["lines"][0]["debit"] == 250000
    assert payload["lines"][1]["account_id"] == 410
    assert payload["lines"][1]["credit"] == 250000


def test_customer_receipt_debits_cash_and_credits_receivable():
    payload = customer_receipt_payload(receipt_id=15, invoice_id=12, invoice_number="C-12",
        received_date="2026-12-31", amount=100000, currency="UZS",
        cash_account_id=101, accounts_receivable_account_id=120)
    assert payload["source_type"] == "customer_receipt"
    assert payload["source_id"] == "15"
    assert payload["lines"][0]["account_id"] == 101
    assert payload["lines"][0]["debit"] == 100000
    assert payload["lines"][1]["account_id"] == 120
    assert payload["lines"][1]["credit"] == 100000


@pytest.mark.parametrize("amount", [0, -10])
def test_customer_invoice_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError):
        customer_invoice_payload(invoice_id=12, invoice_number="C-12",
            issued_date="2026-12-31", amount=amount, currency="UZS",
            accounts_receivable_account_id=120, revenue_account_id=410)


def test_customer_invoice_rejects_invalid_date():
    with pytest.raises(ValueError):
        customer_invoice_payload(invoice_id=12, invoice_number="C-12",
            issued_date="31-12-2026", amount=100, currency="UZS",
            accounts_receivable_account_id=120, revenue_account_id=410)


def test_customer_receipt_rejects_missing_invoice_reference():
    with pytest.raises(ValueError):
        customer_receipt_payload(receipt_id=15, invoice_id=0, invoice_number="C-12",
            received_date="2026-12-31", amount=100, currency="UZS",
            cash_account_id=101, accounts_receivable_account_id=120)
