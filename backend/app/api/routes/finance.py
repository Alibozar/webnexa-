from datetime import date
from decimal import Decimal
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import require_permission
from app.core.permissions import Permission
from app.db import get_db
from app.models.billing import Invoice, Payment, Quote, QuoteItem
from app.models.client import Client
from app.models.project import Project
from app.models.user import User
from app.schemas.billing import FinanceDashboard, InvoiceCreate, InvoiceRead, PaymentCreate, PaymentRead, QuoteCreate, QuoteRead

router = APIRouter(prefix="/finance", tags=["finance"])
FINANCE_MANAGERS = {"owner", "admin", "accountant"}

@router.post("/quotes", response_model=QuoteRead, status_code=status.HTTP_201_CREATED)
async def create_quote(payload: QuoteCreate, db: Annotated[AsyncSession, Depends(get_db)], actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))]):
    if await db.get(Client, payload.client_id) is None:
        raise HTTPException(status_code=422, detail="Client does not exist")
    if payload.project_id is not None and await db.get(Project, payload.project_id) is None:
        raise HTTPException(status_code=422, detail="Project does not exist")
    if payload.valid_until and payload.valid_until < date.today():
        raise HTTPException(status_code=422, detail="Quote validity date cannot be in the past")
    subtotal = sum((item.quantity * item.unit_price for item in payload.items), Decimal("0")).quantize(Decimal("0.01"))
    total = subtotal + payload.tax_amount
    quote = Quote(client_id=payload.client_id, project_id=payload.project_id, number=payload.number, currency=payload.currency, subtotal=subtotal, tax_amount=payload.tax_amount, total=total, valid_until=payload.valid_until, notes=payload.notes, created_by=actor.id)
    db.add(quote)
    await db.flush()
    for item in payload.items:
        db.add(QuoteItem(quote_id=quote.id, description=item.description, quantity=item.quantity, unit_price=item.unit_price, line_total=(item.quantity * item.unit_price).quantize(Decimal("0.01"))))
    await db.commit()
    await db.refresh(quote)
    return quote

@router.post("/invoices", response_model=InvoiceRead, status_code=status.HTTP_201_CREATED)
async def create_invoice(payload: InvoiceCreate, db: Annotated[AsyncSession, Depends(get_db)], actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))]):
    if actor.role not in FINANCE_MANAGERS and not actor.is_superuser:
        raise HTTPException(status_code=403, detail="Only finance managers can issue invoices")
    if await db.get(Client, payload.client_id) is None:
        raise HTTPException(status_code=422, detail="Client does not exist")
    if payload.project_id is not None and await db.get(Project, payload.project_id) is None:
        raise HTTPException(status_code=422, detail="Project does not exist")
    if payload.quote_id is not None:
        quote = await db.get(Quote, payload.quote_id)
        if quote is None or quote.status not in {"accepted", "converted"}:
            raise HTTPException(status_code=422, detail="Invoice requires an accepted quote")
        if quote.client_id != payload.client_id or quote.currency != payload.currency:
            raise HTTPException(status_code=409, detail="Quote client or currency does not match")
        if payload.subtotal != quote.subtotal or payload.tax_amount != quote.tax_amount:
            raise HTTPException(status_code=409, detail="Invoice amounts must match the accepted quote")
        quote.status = "converted"
    if payload.due_on and payload.due_on < date.today():
        raise HTTPException(status_code=422, detail="Invoice due date cannot be in the past")
    invoice = Invoice(client_id=payload.client_id, project_id=payload.project_id, quote_id=payload.quote_id, number=payload.number, currency=payload.currency, subtotal=payload.subtotal, tax_amount=payload.tax_amount, total=payload.subtotal + payload.tax_amount, issued_on=date.today(), due_on=payload.due_on, status="issued", created_by=actor.id)
    db.add(invoice)
    await db.commit()
    await db.refresh(invoice)
    return invoice

@router.get("/invoices", response_model=list[InvoiceRead])
async def list_invoices(db: Annotated[AsyncSession, Depends(get_db)], actor: Annotated[User, Depends(require_permission(Permission.FINANCE_READ))], status_filter: str | None = Query(default=None, alias="status"), limit: int = Query(default=50, ge=1, le=100), offset: int = Query(default=0, ge=0)):
    query = select(Invoice)
    if status_filter: query = query.where(Invoice.status == status_filter)
    result = await db.execute(query.order_by(Invoice.created_at.desc()).limit(limit).offset(offset))
    return list(result.scalars().all())

@router.post("/invoices/{invoice_id}/payments", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
async def record_payment(invoice_id: UUID, payload: PaymentCreate, db: Annotated[AsyncSession, Depends(get_db)], actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))]):
    if actor.role not in FINANCE_MANAGERS and not actor.is_superuser:
        raise HTTPException(status_code=403, detail="Only finance managers can record payments")
    invoice = await db.get(Invoice, invoice_id)
    if invoice is None: raise HTTPException(status_code=404, detail="Invoice not found")
    if invoice.status in {"paid", "cancelled"}: raise HTTPException(status_code=409, detail="Invoice cannot accept further payments")
    paid = await db.scalar(select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.invoice_id == invoice_id, Payment.status == "recorded"))
    if Decimal(str(paid)) + payload.amount > invoice.total:
        raise HTTPException(status_code=409, detail="Payment exceeds invoice outstanding balance")
    payment = Payment(invoice_id=invoice.id, amount=payload.amount, currency=invoice.currency, method=payload.method, reference=payload.reference, received_on=payload.received_on, recorded_by=actor.id)
    db.add(payment)
    new_paid = Decimal(str(paid)) + payload.amount
    invoice.status = "paid" if new_paid == invoice.total else "partially_paid"
    await db.commit()
    await db.refresh(payment)
    return payment

@router.get("/dashboard", response_model=FinanceDashboard)
async def finance_dashboard(db: Annotated[AsyncSession, Depends(get_db)], actor: Annotated[User, Depends(require_permission(Permission.FINANCE_READ))]):
    rows = (await db.execute(select(Invoice))).scalars().all()
    issued = sum((row.total for row in rows if row.status not in {"draft", "cancelled"}), Decimal("0"))
    paid = Decimal("0")
    for row in rows:
        paid += Decimal(str(await db.scalar(select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.invoice_id == row.id, Payment.status == "recorded"))))
    return FinanceDashboard(invoice_count=len(rows), issued_total=issued, paid_total=paid, outstanding_total=issued-paid)
