from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest

import app.services.notification_worker as worker


class FakeSession:
    def __init__(self, item):
        self.item = item
        self.commits = 0

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def scalar(self, statement):
        params = statement.compile().params
        if self.item.claim_token in params.values():
            return self.item
        return None

    async def commit(self):
        self.commits += 1


@pytest.mark.asyncio
async def test_stale_notification_claim_token_is_rejected(monkeypatch):
    current_token = uuid4()
    item = SimpleNamespace(id=uuid4(), claim_token=current_token)
    session = FakeSession(item)
    monkeypatch.setattr(worker, "SessionLocal", lambda: session)

    result = await worker._complete_notification(
        item.id, uuid4(), status="delivered"
    )

    assert result == "claim_lost"
    assert session.commits == 0


@pytest.mark.asyncio
async def test_current_claim_token_marks_notification_delivered(monkeypatch):
    token = uuid4()
    item = SimpleNamespace(
        id=uuid4(), claim_token=token, attempts=2, status="retry",
        delivered_at=None, last_error="previous failure",
        claimed_until=datetime.now(timezone.utc) + timedelta(minutes=1),
        next_attempt_at=datetime.now(timezone.utc),
    )
    session = FakeSession(item)
    monkeypatch.setattr(worker, "SessionLocal", lambda: session)

    result = await worker._complete_notification(item.id, token, status="delivered")

    assert result == "delivered"
    assert item.claim_token is None
    assert item.claimed_until is None
    assert item.delivered_at is not None
    assert item.last_error is None
    assert session.commits == 1


@pytest.mark.asyncio
async def test_transient_failure_uses_exponential_retry_and_preserves_claim_fencing(monkeypatch):
    token = uuid4()
    item = SimpleNamespace(
        id=uuid4(), claim_token=token, attempts=0, status="queued",
        last_error=None, claimed_until=datetime.now(timezone.utc) + timedelta(minutes=1),
        next_attempt_at=None,
    )
    session = FakeSession(item)
    monkeypatch.setattr(worker, "SessionLocal", lambda: session)

    before = datetime.now(timezone.utc)
    result = await worker._complete_notification(
        item.id, token, status="retry", error_type="TimeoutError"
    )
    after = datetime.now(timezone.utc)

    assert result == "retry"
    assert item.attempts == 1
    assert item.last_error == "TimeoutError"
    assert before + timedelta(seconds=30) <= item.next_attempt_at
    assert item.next_attempt_at <= after + timedelta(seconds=30)
    assert item.claim_token is None
    assert item.claimed_until is None


@pytest.mark.asyncio
async def test_fifth_failure_moves_notification_to_dead_letter(monkeypatch):
    token = uuid4()
    item = SimpleNamespace(
        id=uuid4(), claim_token=token, attempts=4, status="retry",
        last_error=None, claimed_until=datetime.now(timezone.utc) + timedelta(minutes=1),
        next_attempt_at=None,
    )
    session = FakeSession(item)
    monkeypatch.setattr(worker, "SessionLocal", lambda: session)

    result = await worker._complete_notification(
        item.id, token, status="retry", error_type="ProviderError"
    )

    assert result == "dead_letter"
    assert item.attempts == 5
    assert item.next_attempt_at is None
    assert item.last_error == "ProviderError"
