import pytest
from app.phase18_payables import outstanding, bill_status, validate_iso_date


def test_supplier_bill_balances_and_status():
    assert outstanding(1000, [250, 250]) == 500
    assert bill_status(1000, []) == "open"
    assert bill_status(1000, [250]) == "partially_paid"
    assert bill_status(1000, [1000]) == "paid"


def test_reject_overpayment_and_invalid_amounts():
    with pytest.raises(ValueError):
        outstanding(100, [101])
    with pytest.raises(ValueError):
        outstanding(100, [0])


def test_iso_date_validation():
    assert validate_iso_date("2026-12-31").isoformat() == "2026-12-31"
    with pytest.raises(ValueError):
        validate_iso_date("31-12-2026")
