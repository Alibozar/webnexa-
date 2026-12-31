import pytest
from pydantic import ValidationError
from app.schemas.notifications import NotificationCreate

def test_notification_accepts_only_in_app_channel():
    item = NotificationCreate(recipient_id="00000000-0000-0000-0000-000000000001",
        event_type="project.status_changed", title="Project updated", message="Your project changed.")
    assert item.channel == "in_app"

def test_notification_rejects_external_channel_until_provider_is_configured():
    with pytest.raises(ValidationError):
        NotificationCreate(recipient_id="00000000-0000-0000-0000-000000000001",
            event_type="project.status_changed", title="Project updated", message="Update", channel="telegram")

def test_notification_accepts_idempotency_key():
    item = NotificationCreate(
        recipient_id="00000000-0000-0000-0000-000000000001",
        event_type="project.status_changed",
        title="Project updated",
        message="Your project changed.",
        event_key="project:123:status:changed",
    )
    assert item.event_key == "project:123:status:changed"


@pytest.mark.parametrize("event_key", ["", "   ", "x" * 181])
def test_notification_rejects_invalid_idempotency_key(event_key):
    with pytest.raises(ValidationError):
        NotificationCreate(
            recipient_id="00000000-0000-0000-0000-000000000001",
            event_type="project.status_changed",
            title="Project updated",
            message="Your project changed.",
            event_key=event_key,
        )
