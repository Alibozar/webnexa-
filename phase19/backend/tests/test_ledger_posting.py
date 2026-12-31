import pytest
from app.ledger_posting import (supplier_bill_posting, supplier_payment_posting,
    customer_invoice_posting, customer_receipt_posting, build_journal_draft)


def assert_balanced(lines, debit_id, credit_id, amount):
    assert len(lines) == 2
    assert lines[0]["account_id"] == debit_id and lines[0]["debit"] == amount
    assert lines[1]["account_id"] == credit_id and lines[1]["credit"] == amount
    assert sum(x["debit"] for x in lines) == sum(x["credit"] for x in lines)


def test_supplier_bill_mapping():
    assert_balanced(supplier_bill_posting(expense_account_id=510, accounts_payable_account_id=210, amount=125000),510,210,125000)


def test_supplier_payment_mapping():
    assert_balanced(supplier_payment_posting(accounts_payable_account_id=210, cash_account_id=101, amount=25000),210,101,25000)


def test_customer_invoice_mapping():
    assert_balanced(customer_invoice_posting(accounts_receivable_account_id=120, revenue_account_id=401, amount=80000),120,401,80000)


def test_customer_receipt_mapping():
    assert_balanced(customer_receipt_posting(cash_account_id=101, accounts_receivable_account_id=120, amount=80000),101,120,80000)


@pytest.mark.parametrize("kwargs", [
    {"expense_account_id":0,"accounts_payable_account_id":210,"amount":100},
    {"expense_account_id":510,"accounts_payable_account_id":510,"amount":100},
    {"expense_account_id":510,"accounts_payable_account_id":210,"amount":0},
])
def test_invalid_supplier_bill_mapping(kwargs):
    with pytest.raises(ValueError): supplier_bill_posting(**kwargs)


def test_journal_draft_validation():
    lines=supplier_bill_posting(expense_account_id=510,accounts_payable_account_id=210,amount=125000)
    draft=build_journal_draft(entry_number="AUTO-SB-001",entry_date="2026-12-31",description="Supplier bill SB-001",created_by="finance@example.com",lines=lines)
    assert draft["status"]=="draft" and draft["total_debit"]==draft["total_credit"]==125000


def test_journal_draft_rejects_date_and_currency_mismatch():
    lines=supplier_bill_posting(expense_account_id=510,accounts_payable_account_id=210,amount=125000)
    with pytest.raises(ValueError): build_journal_draft(entry_number="AUTO-1",entry_date="31-12-2026",description="Bill",created_by="finance@example.com",lines=lines)
    with pytest.raises(ValueError): build_journal_draft(entry_number="AUTO-2",entry_date="2026-12-31",description="Bill",created_by="finance@example.com",lines=lines,currency="USD")
