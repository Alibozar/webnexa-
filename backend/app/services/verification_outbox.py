"""Encrypted, transactional outbox for email verification tokens."""
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.models.verification_email_outbox import VerificationEmailOutbox


def _fernet():
    from cryptography.fernet import Fernet, InvalidToken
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


async def process_verification_email_batch(batch_size: int = 20) -> dict[str, int]:
    from sqlalchemy import or_, select
    from app.db import SessionLocal
    from app.models.verification_email_outbox import VerificationEmailOutbox
    from app.services.message_providers import SMTPEmailProvider
    counts: dict[str, int] = {}
    for _ in range(batch_size):
        async with SessionLocal() as db:
            now = datetime.now(timezone.utc)
            row = await db.scalar(
                select(VerificationEmailOutbox)
                .where(
                    VerificationEmailOutbox.status.in_({"queued", "retry"}),
                    or_(VerificationEmailOutbox.next_attempt_at.is_(None), VerificationEmailOutbox.next_attempt_at <= now),
                )
                .order_by(VerificationEmailOutbox.created_at.asc())
                .limit(1)
                .with_for_update(skip_locked=True)
            )
            if row is None:
                break
            try:
                token = decrypt_verification_token(row.token_ciphertext)
                body = f"Verification token: {token}\\n\\nUse this token at the authenticated verification endpoint. It expires soon and can be used once."
                await SMTPEmailProvider().send(row.recipient, "WEBNEXA email verification", body)
                row.status = "delivered"
                row.delivered_at = datetime.now(timezone.utc)
                row.token_ciphertext = ""
                row.last_error = None
                await db.commit()
                counts["delivered"] = counts.get("delivered", 0) + 1
            except Exception as exc:
                row.attempts += 1
                row.last_error = type(exc).__name__[:500]
                if row.attempts >= 5:
                    row.status = "dead_letter"
                    row.token_ciphertext = ""
                    row.next_attempt_at = None
                    counts["dead_letter"] = counts.get("dead_letter", 0) + 1
                else:
                    row.status = "retry"
                    row.next_attempt_at = datetime.now(timezone.utc) + timedelta(seconds=min(3600, 30 * 2 ** (row.attempts - 1)))
                    counts["retry"] = counts.get("retry", 0) + 1
                await db.commit()
    return counts
