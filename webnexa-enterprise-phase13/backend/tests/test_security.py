from app.admin_auth import hash_password, verify_password


def test_argon2id_hash_and_verify():
    encoded = hash_password("A-strong-test-password-2026!")
    assert encoded.startswith("$argon2id$")
    assert verify_password("A-strong-test-password-2026!", encoded)
    assert not verify_password("wrong-password", encoded)


def test_invalid_or_empty_hash_fails_closed():
    assert not verify_password("anything", "")
    assert not verify_password("anything", "plaintext-password")


def test_finance_amount_validation_rejects_negative_values():
    import pytest
    from pydantic import ValidationError
    from app.admin_schemas import ServicePriceCreate, InvoiceCreate, ExpenseCreate
    with pytest.raises(ValidationError):
        ServicePriceCreate(name="Website", price=-1)
    with pytest.raises(ValidationError):
        InvoiceCreate(invoice_number="INV-1", client_id=1, amount=0)
    with pytest.raises(ValidationError):
        ExpenseCreate(category="Ops", description="Hosting", amount=-10)


def test_notification_schema_rejects_invalid_channel():
    import pytest
    from pydantic import ValidationError
    from app.admin_schemas import NotificationCreate, LeadConvertCreate, CRMTaskUpdate
    with pytest.raises(ValidationError):
        NotificationCreate(channel="sms", recipient="123", body="hello")
    with pytest.raises(ValidationError):
        LeadConvertCreate(deal_amount=-1)
    with pytest.raises(ValidationError):
        CRMTaskUpdate(priority="critical")
