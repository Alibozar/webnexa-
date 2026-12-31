import base64
import hashlib
import hmac
import json
import time
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .config import settings
from .database import get_db
from .models import AdminUser
from sqlalchemy.orm import Session

bearer = HTTPBearer(auto_error=False)
password_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, encoded_hash: str) -> bool:
    if not encoded_hash or not encoded_hash.startswith("$argon2id$"):
        return False
    try:
        return password_hasher.verify(encoded_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def issue_token(user_id: int, email: str, role: str) -> str:
    now = int(time.time())
    payload = _b64(json.dumps({
        "iss": "webnexa-api",
        "aud": "webnexa-admin",
        "sub": email,
        "uid": user_id,
        "iat": now,
        "exp": now + settings.admin_token_ttl_seconds,
        "role": role,
    }, separators=(",", ":")).encode())
    signature = _b64(hmac.new(
        settings.admin_token_secret.encode(), payload.encode(), hashlib.sha256
    ).digest())
    return f"{payload}.{signature}"


ROLE_PERMISSIONS = {
    "super_admin": {"dashboard:read", "leads:read", "leads:update",
                    "content:read", "content:create", "content:update", "content:delete",
                    "users:manage", "audit:read", "crm:read", "crm:manage", "leads:convert", "finance:read", "finance:manage", "payroll:read", "payroll:manage"},
    "manager": {"dashboard:read", "leads:read", "leads:update", "content:read",
                "content:create", "content:update", "audit:read", "crm:read", "crm:manage", "leads:convert", "finance:read", "finance:manage", "payroll:read"},
    "editor": {"content:read", "content:create", "content:update", "crm:read", "finance:read"},
    "sales": {"dashboard:read", "leads:read", "leads:update", "crm:read", "leads:convert"},
}


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> dict:
    if not credentials:
        raise HTTPException(status_code=401, detail="Admin authentication required",
                            headers={"WWW-Authenticate": "Bearer"})
    try:
        payload, signature = credentials.credentials.split(".", 1)
        expected = _b64(hmac.new(
            settings.admin_token_secret.encode(), payload.encode(), hashlib.sha256
        ).digest())
        if not hmac.compare_digest(signature, expected):
            raise ValueError("signature")
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        now = int(time.time())
        role = data.get("role")
        user_id = int(data.get("uid", 0))
        if (data.get("iss") != "webnexa-api" or data.get("aud") != "webnexa-admin"
                or data.get("exp", 0) <= now or data.get("iat", now + 1) > now
                or user_id <= 0 or role not in ROLE_PERMISSIONS):
            raise ValueError("invalid claims")
        user = db.get(AdminUser, user_id)
        if not user or not user.is_active or user.email != data.get("sub") or user.role != role:
            raise ValueError("inactive or changed account")
        return {"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid, expired or inactive admin session",
                            headers={"WWW-Authenticate": "Bearer"})

def require_permission(permission: str):
    def dependency(admin: dict = Depends(get_current_admin)) -> dict:
        if permission not in ROLE_PERMISSIONS.get(admin["role"], set()):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return admin
    return dependency


def require_admin(admin: dict = Depends(get_current_admin)) -> str:
    # Compatibility dependency: authenticated administrator, no extra permission.
    return admin["email"]
