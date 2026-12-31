from collections import defaultdict, deque
from time import monotonic
from fastapi import HTTPException, Request
from .config import settings

# Local MVP safeguard only; use Redis/edge limiting for multi-worker production.
_hits: dict[str, deque[float]] = defaultdict(deque)

def enforce_lead_limit(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    now = monotonic()
    bucket = _hits[ip]
    while bucket and now - bucket[0] > settings.lead_rate_window_seconds:
        bucket.popleft()
    if len(bucket) >= settings.lead_rate_limit:
        raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")
    bucket.append(now)
