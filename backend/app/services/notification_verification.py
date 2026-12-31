"""Token helpers; only token digests are persisted."""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from app.core.config import settings

def create_verification_token() -> str:
    return secrets.token_urlsafe(32)

def token_digest(token: str) -> str:
    return hmac.new(settings.jwt_secret_key.encode(), token.encode(), hashlib.sha256).hexdigest()

def challenge_expiry() -> datetime:
    return datetime.now(timezone.utc) + timedelta(minutes=settings.notification_verification_minutes)
