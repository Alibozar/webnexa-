import pytest
from pydantic import ValidationError

from app.schemas.notification_verification import EmailVerificationConfirm


def test_email_verification_token_is_trimmed():
    payload = EmailVerificationConfirm(token="  abc123  ")
    assert payload.token == "abc123"


@pytest.mark.parametrize("token", ["", "   ", "x" * 201])
def test_email_verification_rejects_empty_or_oversized_tokens(token):
    with pytest.raises(ValidationError):
        EmailVerificationConfirm(token=token)


def test_email_verification_rejects_unexpected_fields():
    with pytest.raises(ValidationError):
        EmailVerificationConfirm(token="abc123", extra="unexpected")
