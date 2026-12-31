from datetime import datetime, timedelta, timezone
from uuid import UUID
import jwt
from pwdlib import PasswordHash
from app.core.config import settings
password_hash = PasswordHash.recommended()
DUMMY_PASSWORD_HASH = password_hash.hash("not-a-real-user-password-for-timing-only")
ALGORITHM = "HS256"
def hash_password(password: str) -> str:
    if len(password) < 12: raise ValueError("Password must contain at least 12 characters")
    return password_hash.hash(password)
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)
def create_access_token(subject: UUID, role: str) -> str:
    if not settings.jwt_secret_key or len(settings.jwt_secret_key) < 32: raise RuntimeError("JWT_SECRET_KEY must be set to a random value of at least 32 characters")
    now = datetime.now(timezone.utc)
    payload = {"sub": str(subject), "role": role, "iat": now, "exp": now + timedelta(minutes=settings.jwt_access_token_minutes)}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=ALGORITHM)
def decode_access_token(token: str) -> dict:
    if not settings.jwt_secret_key or len(settings.jwt_secret_key) < 32: raise RuntimeError("JWT_SECRET_KEY is not configured securely")
    return jwt.decode(token, settings.jwt_secret_key, algorithms=[ALGORITHM], options={"require": ["exp", "iat", "sub"]})
