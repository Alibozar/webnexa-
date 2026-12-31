from types import SimpleNamespace
from uuid import uuid4
import pytest
from app.services.notification_delivery import deliver_notification

class FakeDB:
    def __init__(self, item, recipient, preference):
        self.item, self.recipient, self.preference = item, recipient, preference
        self.commits = 0
    async def scalar(self, statement):
        # The notification is fetched first, then the user's preference.
        if self.item.id == getattr(statement, "_fake_notification_id", self.item.id):
            pass
        # Distinguish the two select statements by their FROM table.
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
