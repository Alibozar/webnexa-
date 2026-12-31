from types import SimpleNamespace
from uuid import uuid4
import pytest
from app.services.notification_delivery import deliver_notification

class FakeDB:
    def __init__(self, item, recipient, preference):
        self.item, self.recipient, self.preference = item, recipient, preference
        self.commits = 0
    async def scalar(self, statement):
        # Distinguish the notification and preference queries by their FROM table.
        table = str(statement)
        if "notifications" in table:
            return self.item
        return self.preference
    async def get(self, model, key):
        return self.recipient
    async def commit(self):
        self.commits += 1

class NeverCalledProvider:
    async def send(self, *args):
        raise AssertionError("Provider must not be called without verified destination")

@pytest.mark.asyncio
async def test_email_delivery_fails_closed_without_verified_address():
    item = SimpleNamespace(id=uuid4(), status="queued", channel="email", recipient_id=uuid4(),
                           title="Test", message="Body", attempts=0, last_error=None, delivered_at=None)
    user = SimpleNamespace(is_active=True, email="person@example.invalid", email_verified_at=None,
                           telegram_chat_id=None, telegram_verified_at=None)
    pref = SimpleNamespace(email_opt_in=True, telegram_opt_in=False)
    db = FakeDB(item, user, pref)
    result = await deliver_notification(db, item.id, email_provider=NeverCalledProvider())
    assert result == "skipped"
    assert item.status == "skipped"


class SuccessfulProvider:
    async def send(self, *args):
        return "sent"


class FailingProvider:
    async def send(self, *args):
        raise RuntimeError("temporary provider outage")


def make_pending_email():
    item = SimpleNamespace(
        id=uuid4(), status="queued", channel="email", recipient_id=uuid4(),
        title="Test", message="Body", attempts=0, last_error=None,
        delivered_at=None, next_attempt_at=None,
    )
    user = SimpleNamespace(
        is_active=True, email="person@example.invalid",
        email_verified_at=object(), telegram_chat_id=None, telegram_verified_at=None,
    )
    pref = SimpleNamespace(email_opt_in=True, telegram_opt_in=False)
    return item, user, pref


@pytest.mark.asyncio
async def test_successful_provider_delivery_marks_notification_delivered():
    item, user, pref = make_pending_email()
    db = FakeDB(item, user, pref)

    result = await deliver_notification(db, item.id, email_provider=SuccessfulProvider())

    assert result == "sent"
    assert item.status == "delivered"
    assert item.delivered_at is not None
    assert item.last_error is None
    assert db.commits == 1


@pytest.mark.asyncio
async def test_transient_provider_failure_schedules_retry():
    item, user, pref = make_pending_email()
    db = FakeDB(item, user, pref)

    result = await deliver_notification(db, item.id, email_provider=FailingProvider())

    assert result == "retry"
    assert item.status == "retry"
    assert item.attempts == 1
    assert item.next_attempt_at is not None
    assert item.last_error == "temporary provider outage"
    assert db.commits == 1


@pytest.mark.asyncio
async def test_fifth_provider_failure_moves_notification_to_dead_letter():
    item, user, pref = make_pending_email()
    item.attempts = 4
    db = FakeDB(item, user, pref)

    result = await deliver_notification(db, item.id, email_provider=FailingProvider())

    assert result == "dead_letter"
    assert item.status == "dead_letter"
    assert item.attempts == 5
    assert item.next_attempt_at is None
    assert db.commits == 1
