from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class AdminLogin(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=12, max_length=200)

class ContentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    kind: Literal["service", "portfolio", "blog"]
    title: str = Field(min_length=2, max_length=180)
    slug: str = Field(min_length=2, max_length=200, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    summary: str = Field(default="", max_length=2000)
    body: str = Field(default="", max_length=20000)
    status: Literal["draft", "published"] = "draft"
    featured: bool = False

class LeadStatusUpdate(BaseModel):
    status: Literal["new", "in_progress", "won", "lost"]


class AdminUserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    email: str = Field(min_length=5, max_length=254)
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=12, max_length=200)
    role: Literal["manager", "editor", "sales"]


class AdminUserUpdate(BaseModel):
    is_active: bool | None = None
    role: Literal["manager", "editor", "sales"] | None = None
    full_name: str | None = Field(default=None, min_length=2, max_length=120)


class CRMClientCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    company_name: str = Field(min_length=2, max_length=180)
    contact_name: str = Field(min_length=2, max_length=120)
    email: str = Field(default="", max_length=254)
    phone: str = Field(default="", max_length=50)
    source: Literal["website", "referral", "telegram", "phone", "other"] = "website"
    notes: str = Field(default="", max_length=4000)


class CRMDealCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    client_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=180)
    stage: Literal["new", "qualified", "proposal", "negotiation", "won", "lost"] = "new"
    amount: int = Field(default=0, ge=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    probability: int = Field(default=10, ge=0, le=100)
    owner_id: int | None = Field(default=None, gt=0)
    expected_close_date: str = Field(default="", max_length=10)
    notes: str = Field(default="", max_length=4000)


class CRMProjectCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    client_id: int = Field(gt=0)
    deal_id: int | None = Field(default=None, gt=0)
    name: str = Field(min_length=2, max_length=180)
    description: str = Field(default="", max_length=6000)
    status: Literal["planned", "active", "on_hold", "completed", "cancelled"] = "planned"
    budget: int = Field(default=0, ge=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    start_date: str = Field(default="", max_length=10)
    due_date: str = Field(default="", max_length=10)


class CRMTaskCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    project_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=180)
    description: str = Field(default="", max_length=4000)
    status: Literal["todo", "in_progress", "blocked", "done"] = "todo"
    priority: Literal["low", "normal", "high", "urgent"] = "normal"
    assignee_id: int | None = Field(default=None, gt=0)
    due_date: str = Field(default="", max_length=10)


class ServicePriceCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=180)
    description: str = Field(default="", max_length=2000)
    unit: str = Field(default="service", min_length=1, max_length=30)
    price: int = Field(ge=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    is_active: bool = True

class QuoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    quote_number: str = Field(min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    client_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=180)
    amount: int = Field(gt=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    status: Literal["draft", "sent", "accepted", "rejected", "expired"] = "draft"
    valid_until: str = Field(default="", max_length=10)
    notes: str = Field(default="", max_length=4000)

class ContractCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    contract_number: str = Field(min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    client_id: int = Field(gt=0)
    project_id: int | None = Field(default=None, gt=0)
    title: str = Field(min_length=2, max_length=180)
    amount: int = Field(gt=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    status: Literal["draft", "signed", "completed", "terminated"] = "draft"
    signed_date: str = Field(default="", max_length=10)
    file_reference: str = Field(default="", max_length=500)

class InvoiceCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    invoice_number: str = Field(min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    client_id: int = Field(gt=0)
    project_id: int | None = Field(default=None, gt=0)
    amount: int = Field(gt=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    status: Literal["issued", "partially_paid", "paid", "overdue", "void"] = "issued"
    issued_date: str = Field(default="", max_length=10)
    due_date: str = Field(default="", max_length=10)

class PaymentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    invoice_id: int = Field(gt=0)
    amount: int = Field(gt=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    method: Literal["cash", "bank", "card", "online", "other"] = "bank"
    reference: str = Field(default="", max_length=120)
    paid_date: str = Field(default="", max_length=10)

class ExpenseCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    project_id: int | None = Field(default=None, gt=0)
    category: str = Field(min_length=2, max_length=60)
    description: str = Field(min_length=2, max_length=240)
    amount: int = Field(gt=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"
    expense_date: str = Field(default="", max_length=10)


class LeadConvertCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    company_name: str | None = Field(default=None, min_length=2, max_length=180)
    contact_name: str | None = Field(default=None, min_length=2, max_length=120)
    source: Literal["website", "referral", "telegram", "phone", "other"] = "website"
    create_deal: bool = True
    deal_title: str | None = Field(default=None, min_length=2, max_length=180)
    deal_amount: int = Field(default=0, ge=0, le=10_000_000_000_000)
    currency: Literal["UZS", "USD", "EUR"] = "UZS"


class CRMTaskUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=4000)
    status: Literal["todo", "in_progress", "blocked", "done"] | None = None
    priority: Literal["low", "normal", "high", "urgent"] | None = None
    assignee_id: int | None = Field(default=None, gt=0)
    due_date: str | None = Field(default=None, max_length=10)


class NotificationCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    channel: Literal["email", "telegram"] = "email"
    recipient: str = Field(min_length=3, max_length=254)
    subject: str = Field(default="", max_length=180)
    body: str = Field(min_length=2, max_length=4000)


class TaxRuleCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    code: str = Field(min_length=2, max_length=40, pattern=r"^[A-Za-z0-9_-]+$")
    name: str = Field(min_length=2, max_length=120)
    rate_bps: int = Field(ge=0, le=10000)
    effective_from: str = Field(default="", max_length=10)
    effective_to: str = Field(default="", max_length=10)
    active: bool = True

class PayrollCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    employee_id: int = Field(gt=0)
    period: str = Field(pattern=r"^\\d{4}-(0[1-9]|1[0-2])$")
    base_salary: int = Field(ge=0, le=10_000_000_000)
    bonus: int = Field(default=0, ge=0, le=10_000_000_000)
    other_deductions: int = Field(default=0, ge=0, le=10_000_000_000)
    income_tax_bps: int = Field(ge=0, le=10000)
    employer_contribution_bps: int = Field(ge=0, le=10000)
    notes: str = Field(default="", max_length=2000)

class PayrollStatusUpdate(BaseModel):
    status: Literal["draft", "approved", "paid"]
