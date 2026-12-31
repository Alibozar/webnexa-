"""Single-use, expiring verification challenges for email and Telegram destinations."""
import uuid
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, Uuid, func, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class NotificationVerificationChallenge(Base):
    __tablename__ = "notification_verification_challenges"
    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    channel: Mapped[str] = mapped_column(String(16), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__ = (Index("ix_notification_challenge_user_channel", "user_id", "channel"),)
