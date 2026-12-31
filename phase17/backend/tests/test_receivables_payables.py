from app.receivables_payables import aging_bucket, aging_report, outstanding_amount, record_payment
import pytest

def test_aging_buckets():
    assert [aging_bucket(x) for x in (0,30,31,61,91)] == ["current","1_30","31_60","61_90","over_90"]

def test_partial_payment():
    assert outstanding_amount(1000,[200,300]) == 500
    assert record_payment(1000,[200],300) == 500

def test_aging_report():
    result=aging_report([{"number":"INV-1","amount":1000,"due_date":"2026-01-01","payments":[200]}],"2026-12-31")
    assert result["total_outstanding"] == 800
    assert result["documents"][0]["aging_bucket"] == "over_90"

def test_reject_overpayment():
    with pytest.raises(ValueError): outstanding_amount(100,[101])
