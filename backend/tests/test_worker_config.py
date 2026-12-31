import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_worker_poll_and_batch_settings_are_independent():
    settings = Settings(
        project_event_worker_poll_seconds=7,
        project_event_worker_batch_size=40,
        verification_email_worker_poll_seconds=11,
        verification_email_worker_batch_size=15,
    )

    assert settings.project_event_worker_poll_seconds == 7
    assert settings.project_event_worker_batch_size == 40
    assert settings.verification_email_worker_poll_seconds == 11
    assert settings.verification_email_worker_batch_size == 15
    assert settings.notification_worker_poll_seconds == 3
    assert settings.notification_worker_batch_size == 25


@pytest.mark.parametrize(
    "override",
    [
        {"project_event_worker_poll_seconds": 0},
        {"project_event_worker_batch_size": 0},
        {"verification_email_worker_poll_seconds": 301},
        {"verification_email_worker_batch_size": 501},
    ],
)
def test_worker_settings_reject_out_of_range_values(override):
    with pytest.raises(ValidationError):
        Settings(**override)
