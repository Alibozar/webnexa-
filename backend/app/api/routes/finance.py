from datetime import date
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.core.permissions import Permission
from app.db import get_db
from app.models.billing import Invoice, Payment, Quote, QuoteItem
from app.models.client import Client
from app.models.project import Project
from app.models.user import User
from app.schemas.billing import (
    FinanceDashboard, InvoiceCreate, InvoiceRead, PaymentCreate, PaymentRead,
    QuoteCreate, QuoteRead, QuoteStatusUpdate,
)

router = APIRouter(prefix="/finance", tags=["finance"])
FINANCE_MANAGERS = {"owner", "admin", "accountant"}
QUOTE_TRANSITIONS = {
    "draft": {"sent", "expired"},
    "sent": {"accepted", "rejected", "expired"},
}
TERMINAL_QUOTE_STATES = {"accepted", "rejected", "expired", "converted"}


def _require_finance_manager(actor: User) -> None:
    if actor.role not in FINANCE_MANAGERS and not actor.is_superuser:
        raise HTTPException(status_code=403, detail="Only finance managers can perform this action")


async def _validate_client_project(db: AsyncSession, client_id: UUID, project_id: UUID | None) -> Project | None:
    if await db.get(Client, client_id) is None:
        raise HTTPException(status_code=422, detail="Client does not exist")
    if project_id is None:
        return None
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=422, detail="Project does not exist")
    if project.client_id != client_id:
        raise HTTPException(status_code=409, detail="Project does not belong to the selected client")
    return project


@router.post("/quotes", response_model=QuoteRead, status_code=status.HTTP_201_CREATED)
async def create_quote(
    payload: QuoteCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))],
):
    await _validate_client_project(db, payload.client_id, payload.project_id)
    if payload.valid_until and payload.valid_until < date.today():
        raise HTTPException(status_code=422, detail="Quote validity date cannot be in the past")
    subtotal = sum((item.quantity * item.unit_price for item in payload.items), Decimal("0")).quantize(Decimal("0.01"))
    quote = Quote(
        client_id=payload.client_id, project_id=payload.project_id,
        number=payload.number, currency=payload.currency, subtotal=subtotal,
        tax_amount=payload.tax_amount, total=subtotal + payload.tax_amount,
        valid_until=payload.valid_until, notes=payload.notes, created_by=actor.id,
    )
    db.add(quote)
    await db.flush()
    for item in payload.items:
        db.add(QuoteItem(
            quote_id=quote.id, description=item.description, quantity=item.quantity,
            unit_price=item.unit_price,
            line_total=(item.quantity * item.unit_price).quantize(Decimal("0.01")),
        ))
    await db.commit()
    await db.refresh(quote)
    return quote


@router.patch("/quotes/{quote_id}/status", response_model=QuoteRead)
async def update_quote_status(
    quote_id: UUID,
    payload: QuoteStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))],
):
    _require_finance_manager(actor)
    quote = await db.scalar(select(Quote).where(Quote.id == quote_id).with_for_update())
    if quote is None:
        raise HTTPException(status_code=404, detail="Quote not found")
    if payload.status not in QUOTE_TRANSITIONS.get(quote.status, set()):
        raise HTTPException(status_code=409, detail=f"Transition from {quote.status} to {payload.status} is not allowed")
    if payload.status == "accepted" and quote.valid_until and quote.valid_until < date.today():
        raise HTTPException(status_code=409, detail="Expired quote cannot be accepted")
    quote.status = payload.status
    await db.commit()
    await db.refresh(quote)
    return quote


@router.post("/invoices", response_model=InvoiceRead, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    payload: InvoiceCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))],
):
    _require_finance_manager(actor)
    await _validate_client_project(db, payload.client_id, payload.project_id)
    quote = None
    if payload.quote_id is not None:
        quote = await db.scalar(select(Quote).where(Quote.id == payload.quote_id).with_for_update())
        if quote is None or quote.status != "accepted":
            raise HTTPException(status_code=422, detail="Invoice requires an accepted quote")
        if quote.client_id != payload.client_id or quote.currency != payload.currency:
            raise HTTPException(status_code=409, detail="Quote client or currency does not match")
        if quote.project_id != payload.project_id:
            raise HTTPException(status_code=409, detail="Invoice project must match the accepted quote")
        if payload.subtotal != quote.subtotal or payload.tax_amount != quote.tax_amount:
            raise HTTPException(status_code=409, detail="Invoice amounts must match the accepted quote")
    if payload.due_on and payload.due_on < date.today():
        raise HTTPException(status_code=422, detail="Invoice due date cannot be in the past")
    invoice = Invoice(
        client_id=payload.client_id, project_id=payload.project_id,
        quote_id=payload.quote_id, number=payload.number, currency=payload.currency,
        subtotal=payload.subtotal, tax_amount=payload.tax_amount,
        total=payload.subtotal + payload.tax_amount, issued_on=date.today(),
        due_on=payload.due_on, status="issued", created_by=actor.id,
    )
    db.add(invoice)
    if quote is not None:
        quote.status = "converted"
    await db.commit()
    await db.refresh(invoice)
    return invoice


@router.get("/invoices", response_model=list[InvoiceRead])
async def list_invoices(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_READ))],
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = select(Invoice)
    if status_filter:
        query = query.where(Invoice.status == status_filter)
    result = await db.execute(query.order_by(Invoice.created_at.desc()).limit(limit).offset(offset))
    return list(result.scalars().all())


@router.post("/invoices/{invoice_id}/payments", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
async def record_payment(
    invoice_id: UUID,
    payload: PaymentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key", min_length=8, max_length=128)] = None,
):
    _require_finance_manager(actor)
    invoice = await db.scalar(select(Invoice).where(Invoice.id == invoice_id).with_for_update())
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if idempotency_key:
        existing = await db.scalar(select(Payment).where(Payment.idempotency_key == idempotency_key))
        if existing is not None:
            same = (
                existing.invoice_id == invoice_id
                and existing.amount == payload.amount
                and existing.method == payload.method
                and existing.reference == payload.reference
                and existing.received_on == payload.received_on
            )
            if not same:
                raise HTTPException(status_code=409, detail="Idempotency key was already used with a different payment")
            return existing
    if invoice.status in {"paid", "cancelled"}:
        raise HTTPException(status_code=409, detail="Invoice cannot accept further payments")
    paid = await db.scalar(
        select(func.coalesce(func.sum(Payment.amount), 0)).where(
            Payment.invoice_id == invoice_id, Payment.status == "recorded"
        )
    )
    new_paid = Decimal(str(paid)) + payload.amount
    if new_paid > invoice.total:
        raise HTTPException(status_code=409, detail="Payment exceeds invoice outstanding balance")
    payment = Payment(
        invoice_id=invoice.id, amount=payload.amount, currency=invoice.currency,
        method=payload.method, reference=payload.reference,
        received_on=payload.received_on, recorded_by=actor.id,
        idempotency_key=idempotency_key,
    )
    db.add(payment)
    invoice.status = "paid" if new_paid == invoice.total else "partially_paid"
    await db.commit()
    await db.refresh(payment)
    return payment


@router.patch("/invoices/{invoice_id}/cancel", response_model=InvoiceRead)
async def cancel_invoice(
    invoice_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_WRITE))],
):
    _require_finance_manager(actor)
    invoice = await db.scalar(select(Invoice).where(Invoice.id == invoice_id).with_for_update())
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if invoice.status == "cancelled":
        return invoice
    if invoice.status == "paid":
        raise HTTPException(status_code=409, detail="Paid invoice cannot be cancelled; refund or credit-note workflow is required")
    paid = await db.scalar(
        select(func.coalesce(func.sum(Payment.amount), 0)).where(
            Payment.invoice_id == invoice_id, Payment.status == "recorded"
        )
    )
    if Decimal(str(paid)) > 0:
        raise HTTPException(status_code=409, detail="Invoice with recorded payments cannot be cancelled")
    invoice.status = "cancelled"
    await db.commit()
    await db.refresh(invoice)
    return invoice


@router.get("/dashboard", response_model=FinanceDashboard)
async def finance_dashboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    actor: Annotated[User, Depends(require_permission(Permission.FINANCE_READ))],
):
    invoice_count, issued_total = (await db.execute(
        select(func.count(Invoice.id), func.coalesce(func.sum(Invoice.total), 0))
        .where(Invoice.status.notin_({"draft", "cancelled"}))
    )).one()
    paid_total = await db.scalar(
        select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.status == "recorded")
    )
    issued = Decimal(str(issued_total))
    paid = Decimal(str(paid_total))
    return FinanceDashboard(
        invoice_count=invoice_count, issued_total=issued, paid_total=paid,
        outstanding_total=issued - paid,
    )
