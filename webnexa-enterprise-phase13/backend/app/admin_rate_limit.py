from collections import defaultdict, deque
from time import monotonic
from fastapi import HTTPException, Request
from .config import settings

_attempts: dict[str, deque[float]] = defaultdict(deque)


def enforce_admin_login_limit(request: Request) -> None:
    # Proxy deployments must configure trusted proxy handling before relying on client IP.
    key = request.client.host if request.client else "unknown"
    now = monotonic()
    window = settings.admin_login_rate_window_seconds
    bucket = _attempts[key]
    while bucket and now - bucket[0] > window:
        bucket.popleft()
    if len(bucket) >= settings.admin_login_rate_limit:
        raise HTTPException(status_code=429, detail="Too many sign-in attempts. Try again later.")
    bucket.append(now)
