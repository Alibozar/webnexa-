from datetime import date, datetime
from decimal import Decimal
from uuid import UUID
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Currency = Annotated[str, StringConstraints(to_upper=True, pattern="^(UZS|USD|EUR|RUB)$")]

class QuoteItemCreate(BaseModel):
    description: str = Field(min_length=2, max_length=240)
    quantity: Decimal = Field(gt=0, max_digits=12, decimal_places=3)
    unit_price: Decimal = Field(ge=0, max_digits=18, decimal_places=2)

class QuoteCreate(BaseModel):
    client_id: UUID
    project_id: UUID | None = None
    number: str = Field(min_length=3, max_length=40)
    currency: Currency = "UZS"
    tax_amount: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    valid_until: date | None = None
    notes: str | None = Field(default=None, max_length=5000)
    items: list[QuoteItemCreate] = Field(min_length=1, max_length=100)

class QuoteStatusUpdate(BaseModel):
    status: str = Field(pattern="^(sent|accepted|rejected|expired)$")

class QuoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    client_id: UUID
    project_id: UUID | None
    number: str
    status: str
    currency: str
    subtotal: Decimal
    tax_amount: Decimal
    total: Decimal
    valid_until: date | None
    created_at: datetime

class InvoiceCreate(BaseModel):
    client_id: UUID
    project_id: UUID | None = None
    quote_id: UUID | None = None
    number: str = Field(min_length=3, max_length=40)
    currency: Currency = "UZS"
    subtotal: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    tax_amount: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    due_on: date | None = None

class InvoiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    client_id: UUID
    project_id: UUID | None
    quote_id: UUID | None
    number: str
    status: str
    currency: str
    subtotal: Decimal
    tax_amount: Decimal
    total: Decimal
    issued_on: date | None
    due_on: date | None
    created_at: datetime

class PaymentCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    method: str = Field(pattern="^(bank_transfer|cash|card|other)$")
    reference: str | None = Field(default=None, max_length=120)
    received_on: date

class PaymentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    invoice_id: UUID
    amount: Decimal
    currency: str
    method: str
    reference: str | None
    status: str
    received_on: date
    created_at: datetime

class FinanceDashboard(BaseModel):
    invoice_count: int
    issued_total: Decimal
    paid_total: Decimal
    outstanding_total: Decimal
