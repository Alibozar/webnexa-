from datetime import datetime
import pytest
from pydantic import ValidationError
from app.schemas.notifications import NotificationPreferenceUpdate

def test_notification_preferences_accept_supported_locales():
    payload = NotificationPreferenceUpdate(locale="ru", in_app_enabled=False)
    assert payload.locale == "ru"
    assert payload.in_app_enabled is False

def test_notification_preferences_reject_unsupported_locale():
    with pytest.raises(ValidationError):
        NotificationPreferenceUpdate(locale="de")

def test_external_channel_choices_are_explicit_booleans():
    payload = NotificationPreferenceUpdate(email_opt_in=True, telegram_opt_in=False)
    assert payload.email_opt_in is True
    assert payload.telegram_opt_in is False
