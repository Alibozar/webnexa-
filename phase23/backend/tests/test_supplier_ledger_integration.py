import pytest
from app.supplier_ledger_integration import supplier_bill_payload, supplier_payment_payload


def test_supplier_bill_payload_debits_expense_and_credits_payable():
    payload = supplier_bill_payload(bill_id=7, bill_number="INV-7", issued_date="2026-12-31",
        amount=125000, currency="UZS", expense_account_id=510, accounts_payable_account_id=210)
    assert payload["source_type"] == "supplier_bill"
    assert payload["source_id"] == "7"
    assert payload["lines"][0]["account_id"] == 510
    assert payload["lines"][0]["debit"] == 125000
    assert payload["lines"][1]["account_id"] == 210
    assert payload["lines"][1]["credit"] == 125000


def test_supplier_payment_payload_debits_payable_and_credits_cash():
    payload = supplier_payment_payload(payment_id=9, bill_id=7, bill_number="INV-7",
        paid_date="2026-12-31", amount=50000, currency="UZS",
        accounts_payable_account_id=210, cash_account_id=101)
    assert payload["source_type"] == "supplier_bill_payment"
    assert payload["source_id"] == "9"
    assert payload["lines"][0]["account_id"] == 210
    assert payload["lines"][0]["debit"] == 50000
    assert payload["lines"][1]["account_id"] == 101
    assert payload["lines"][1]["credit"] == 50000


@pytest.mark.parametrize("amount", [0, -1])
def test_supplier_bill_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError):
        supplier_bill_payload(bill_id=7, bill_number="INV-7", issued_date="2026-12-31",
            amount=amount, currency="UZS", expense_account_id=510, accounts_payable_account_id=210)


def test_supplier_bill_rejects_invalid_date():
    with pytest.raises(ValueError):
        supplier_bill_payload(bill_id=7, bill_number="INV-7", issued_date="31-12-2026",
            amount=100, currency="UZS", expense_account_id=510, accounts_payable_account_id=210)
