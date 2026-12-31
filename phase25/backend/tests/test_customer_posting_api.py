from app.customer_posting_api import (
    OperationalPostingError,
    submit_customer_invoice,
    submit_customer_receipt,
)


def invoice_fields():
    return dict(invoice_id=11, invoice_number="INV-11", issued_date="2026-12-31",
                amount=125000, currency="UZS",
                accounts_receivable_account_id=1100, revenue_account_id=4000)


def receipt_fields():
    return dict(receipt_id=21, invoice_id=11, invoice_number="INV-11",
                received_date="2026-12-31", amount=125000, currency="UZS",
                cash_account_id=1000, accounts_receivable_account_id=1100)


def test_invoice_submits_to_operational_posting_endpoint_and_returns_result():
    calls = []
    def transport(path, payload, key):
        calls.append((path, payload, key))
        return {"id": 8, "journal_entry_id": 31, "status": "draft"}
    result = submit_customer_invoice(transport=transport, **invoice_fields())
    assert result["journal_entry_id"] == 31
    assert calls[0][0] == "/api/v1/admin/ledger/operational-postings"
    assert calls[0][1]["lines"][0]["debit"] == 125000
    assert calls[0][1]["lines"][1]["credit"] == 125000
    assert calls[0][2] == "customer_invoice:11:invoice_recognized:v1"


def test_receipt_submits_with_stable_idempotency_key():
    calls = []
    def transport(path, payload, key):
        calls.append((path, payload, key))
        return {"id": 9}
    submit_customer_receipt(transport=transport, **receipt_fields())
    assert calls[0][2] == "customer_receipt:21:receipt_recognized:v1"
    assert calls[0][1]["lines"][0]["debit"] == 125000
    assert calls[0][1]["lines"][1]["credit"] == 125000


def test_transport_exception_is_wrapped():
    def broken(*args):
        raise OSError("network down")
    try:
        submit_customer_invoice(transport=broken, **invoice_fields())
    except OperationalPostingError as exc:
        assert "request failed" in str(exc)
    else:
        assert False, "expected OperationalPostingError"


def test_api_error_is_rejected():
    def rejected(*args):
        return {"status": "error", "message": "period closed"}
    try:
        submit_customer_invoice(transport=rejected, **invoice_fields())
    except OperationalPostingError as exc:
        assert "period closed" in str(exc)
    else:
        assert False, "expected OperationalPostingError"


def test_response_without_identifier_is_rejected():
    try:
        submit_customer_invoice(transport=lambda *args: {"status": "draft"}, **invoice_fields())
    except OperationalPostingError as exc:
        assert "identifier" in str(exc)
    else:
        assert False, "expected OperationalPostingError"
