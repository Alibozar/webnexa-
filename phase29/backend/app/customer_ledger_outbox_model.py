"""Phase 29 reference model: lease-aware customer ledger outbox."""
from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, Index, Integer, String, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class CustomerLedgerOutbox(Base):
    __tablename__ = "customer_ledger_outbox"
    __table_args__ = (
        CheckConstraint("status IN ('pending','processing','delivered','failed','dead_letter')", name="ck_customer_ledger_outbox_status"),
        CheckConstraint("attempts >= 0", name="ck_customer_ledger_outbox_attempts"),
        Index("ix_customer_ledger_outbox_pending", "retry_after", "created_at",
              postgresql_where=text("status IN ('pending','failed')")),
        Index("ix_customer_ledger_outbox_lease", "lease_until",
              postgresql_where=text("status = 'processing'")),
    )
    event_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    idempotency_key: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(80), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="pending")
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_error: Mapped[str | None] = mapped_column(String(500))
    retry_after: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    response: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
