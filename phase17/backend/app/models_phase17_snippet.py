# Phase 17 model additions.
# Merge these classes into backend/app/models.py after the existing model declarations.
# They intentionally use the project's existing Base, Mapped, mapped_column,
# Integer, String, DateTime, datetime, timezone imports.

class SupplierBill(Base):
    __tablename__ = "supplier_bills"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    bill_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    supplier_name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    description: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="UZS")
    issued_date: Mapped[str] = mapped_column(String(10), nullable=False)
    due_date: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open", index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


class SupplierBillPayment(Base):
    __tablename__ = "supplier_bill_payments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    supplier_bill_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    paid_date: Mapped[str] = mapped_column(String(10), nullable=False)
    reference: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
