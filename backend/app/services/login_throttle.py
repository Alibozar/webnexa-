"""PostgreSQL-backed atomic login throttling."""
import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from sqlalchemy import case, delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.models.login_attempt import LoginAttempt

WINDOW_SECONDS = 15 * 60
MAX_FAILURES = 5
COOLDOWN_SECONDS = 15 * 60


def _utcnow() -> datetime:
    """Clock seam for deterministic expiry tests; production uses UTC wall time."""
    return datetime.now(timezone.utc)

def _digest(raw_key: str) -> str:
    secret = settings.login_throttle_hmac_secret
    if len(secret) < 32:
        raise RuntimeError("LOGIN_THROTTLE_HMAC_SECRET must contain at least 32 characters")
    return hmac.new(secret.encode(), raw_key.encode(), hashlib.sha256).hexdigest()

def _keys(username: str, client_host: str) -> tuple[str, str]:
    normalized = username.strip().casefold()
    return _digest("account:" + normalized), _digest("ip:" + client_host)

async def is_login_blocked(db: AsyncSession, username: str, client_host: str) -> bool:
    account_key, ip_key = _keys(username, client_host)
    now = _utcnow()
    result = await db.execute(
        select(LoginAttempt.blocked_until).where(LoginAttempt.key_hash.in_([account_key, ip_key]))
    )
    return any(until is not None and until > now for until in result.scalars().all())

async def record_login_failure(db: AsyncSession, username: str, client_host: str) -> None:
    now = _utcnow()
    for key in _keys(username, client_host):
        stmt = insert(LoginAttempt).values(
            id=uuid4(), key_hash=key, attempts=1, window_started_at=now, blocked_until=None
        ).on_conflict_do_update(
            index_elements=[LoginAttempt.key_hash],
            set_={
                "attempts": case(
                    (LoginAttempt.window_started_at <= now - timedelta(seconds=WINDOW_SECONDS), 1),
                    else_=LoginAttempt.attempts + 1,
                ),
                "window_started_at": case(
                    (LoginAttempt.window_started_at <= now - timedelta(seconds=WINDOW_SECONDS), now),
                    else_=LoginAttempt.window_started_at,
                ),
                "blocked_until": case(
                    (LoginAttempt.window_started_at <= now - timedelta(seconds=WINDOW_SECONDS), None),
                    (LoginAttempt.attempts + 1 >= MAX_FAILURES, now + timedelta(seconds=COOLDOWN_SECONDS)),
                    else_=LoginAttempt.blocked_until,
                ),
                "updated_at": now,
            }
        )
        await db.execute(stmt)
    await db.commit()

async def clear_login_failures(db: AsyncSession, username: str, client_host: str) -> None:
    # A successful login resets only this account's failures. Keep the IP counter:
    # deleting it here would let one valid account erase shared-IP abuse history.
    account_key, _ip_key = _keys(username, client_host)
    await db.execute(delete(LoginAttempt).where(LoginAttempt.key_hash == account_key))
    await db.commit()
