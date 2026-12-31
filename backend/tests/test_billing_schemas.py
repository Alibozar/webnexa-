import pytest
from decimal import Decimal
from pydantic import ValidationError
from app.schemas.billing import QuoteCreate, QuoteItemCreate, InvoiceCreate, PaymentCreate, QuoteStatusUpdate

def test_quote_requires_at_least_one_item():
    with pytest.raises(ValidationError):
        QuoteCreate(client_id="00000000-0000-0000-0000-000000000001", number="Q-1", items=[])

def test_quote_item_quantity_must_be_positive():
    with pytest.raises(ValidationError):
        QuoteItemCreate(description="Website design", quantity=0, unit_price=Decimal("100"))

def test_invoice_amount_must_be_positive():
    with pytest.raises(ValidationError):
        InvoiceCreate(client_id="00000000-0000-0000-0000-000000000001", number="I-1", subtotal=0)

def test_payment_amount_must_be_positive():
    with pytest.raises(ValidationError):
        PaymentCreate(amount=0, method="cash", received_on="2026-12-31")

def test_currency_is_restricted():
    with pytest.raises(ValidationError):
        QuoteCreate(client_id="00000000-0000-0000-0000-000000000001", number="Q-1", currency="XYZ", items=[{"description":"Design", "quantity":1, "unit_price":10}])

@pytest.mark.parametrize("state", ["sent", "accepted", "rejected", "expired"])
def test_quote_status_transition_schema_accepts_supported_targets(state):
    assert QuoteStatusUpdate(status=state).status == state

def test_quote_status_transition_schema_rejects_converted_target():
    with pytest.raises(ValidationError):
        QuoteStatusUpdate(status="converted")
