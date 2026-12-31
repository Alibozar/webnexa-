"""Encrypted verification email outbox with short database leases."""
import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.models.verification_email_outbox import VerificationEmailOutbox


def _fernet():
    from cryptography.fernet import Fernet
    key = settings.verification_token_encryption_key
    if not key:
        raise RuntimeError("Verification token encryption key is not configured")
    try:
        return Fernet(key.encode("ascii"))
    except (ValueError, TypeError) as exc:
        raise RuntimeError("Verification token encryption key is invalid") from exc


def encrypt_verification_token(token: str) -> str:
    return _fernet().encrypt(token.encode("utf-8")).decode("ascii")


def decrypt_verification_token(ciphertext: str) -> str:
    from cryptography.fernet import InvalidToken
    try:
        return _fernet().decrypt(ciphertext.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeError, ValueError) as exc:
        raise RuntimeError("Verification token payload could not be decrypted") from exc


async def enqueue_verification_email(db: AsyncSession, recipient: str, ciphertext: str) -> None:
    db.add(VerificationEmailOutbox(recipient=recipient, token_ciphertext=ciphertext, status="queued"))


async def _claim_one(lease_seconds: int = 120):
    """Claim one due row and commit before any external provider I/O."""
    from app.db import SessionLocal
    async with SessionLocal() as db:
        now = datetime.now(timezone.utc)
        row = await db.scalar(
            select(VerificationEmailOutbox)
            .where(
                VerificationEmailOutbox.status.in_({"queued", "retry"}),
                or_(VerificationEmailOutbox.next_attempt_at.is_(None),
                    VerificationEmailOutbox.next_attempt_at <= now),
                or_(VerificationEmailOutbox.claimed_until.is_(None),
                    VerificationEmailOutbox.claimed_until <= now),
            )
            .order_by(VerificationEmailOutbox.created_at.asc())
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if row is None:
            return None
        claim_token = uuid.uuid4()
        row.claim_token = claim_token
        row.claimed_until = now + timedelta(seconds=lease_seconds)
        payload = (row.id, claim_token, row.recipient, row.token_ciphertext)
        await db.commit()
        return payload


async def _finish_claim(row_id, claim_token, *, delivered: bool, error_type: str | None = None) -> str:
    from app.db import SessionLocal
    async with SessionLocal() as db:
        row = await db.scalar(
            select(VerificationEmailOutbox)
            .where(
                VerificationEmailOutbox.id == row_id,
                VerificationEmailOutbox.claim_token == claim_token,
            )
            .with_for_update()
        )
        if row is None:
            return "claim_lost"
        now = datetime.now(timezone.utc)
        row.claim_token = None
        row.claimed_until = None
        if delivered:
            row.status = "delivered"
            row.delivered_at = now
            row.token_ciphertext = ""
            row.last_error = None
            outcome = "delivered"
        else:
            row.attempts += 1
            row.last_error = (error_type or "DeliveryError")[:500]
            if row.attempts >= 5:
                row.status = "dead_letter"
                row.token_ciphertext = ""
                row.next_attempt_at = None
                outcome = "dead_letter"
            else:
                row.status = "retry"
                row.next_attempt_at = now + timedelta(
                    seconds=min(3600, 30 * 2 ** (row.attempts - 1))
                )
                outcome = "retry"
        await db.commit()
        return outcome


async def process_verification_email_batch(batch_size: int = 20) -> dict[str, int]:
    from app.services.message_providers import SMTPEmailProvider
    if batch_size < 1 or batch_size > 500:
        raise ValueError("batch_size must be between 1 and 500")
    counts: dict[str, int] = {}
    for _ in range(batch_size):
        claimed = await _claim_one()
        if claimed is None:
            break
        row_id, claim_token, recipient, ciphertext = claimed
        try:
            token = decrypt_verification_token(ciphertext)
            body = (
                f"Verification token: {token}\n\n"
                "Use this token at the authenticated verification endpoint. "
                "It expires soon and can be used once."
            )
            await SMTPEmailProvider().send(
                recipient, "WEBNEXA email verification", body
            )
            outcome = await _finish_claim(row_id, claim_token, delivered=True)
        except Exception as exc:
            outcome = await _finish_claim(
                row_id, claim_token, delivered=False, error_type=type(exc).__name__
            )
        counts[outcome] = counts.get(outcome, 0) + 1
    return counts
