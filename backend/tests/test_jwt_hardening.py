from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core import security


def test_access_token_contains_and_validates_issuer_audience(monkeypatch):
    monkeypatch.setattr(security.settings, "jwt_secret_key", "s" * 64)
    monkeypatch.setattr(security.settings, "jwt_access_token_minutes", 30)
    monkeypatch.setattr(security.settings, "jwt_issuer", "webnexa-api")
    monkeypatch.setattr(security.settings, "jwt_audience", "webnexa-clients")

    token = security.create_access_token(uuid4(), "owner")
    payload = security.decode_access_token(token)

    assert payload["iss"] == "webnexa-api"
    assert payload["aud"] == "webnexa-clients"
    assert payload["sub"]


@pytest.mark.parametrize(
    ("claim", "value", "error"),
    [
        ("iss", "untrusted-issuer", jwt.InvalidIssuerError),
        ("aud", "untrusted-audience", jwt.InvalidAudienceError),
    ],
)
def test_access_token_rejects_wrong_issuer_or_audience(monkeypatch, claim, value, error):
    secret = "s" * 64
    monkeypatch.setattr(security.settings, "jwt_secret_key", secret)
    monkeypatch.setattr(security.settings, "jwt_issuer", "webnexa-api")
    monkeypatch.setattr(security.settings, "jwt_audience", "webnexa-clients")
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(uuid4()),
        "iat": now,
        "exp": now + timedelta(minutes=5),
        "iss": "webnexa-api",
        "aud": "webnexa-clients",
    }
    payload[claim] = value
    token = jwt.encode(payload, secret, algorithm="HS256")

    with pytest.raises(error):
        security.decode_access_token(token)


def test_access_token_rejects_expired_token(monkeypatch):
    secret = "s" * 64
    monkeypatch.setattr(security.settings, "jwt_secret_key", secret)
    monkeypatch.setattr(security.settings, "jwt_issuer", "webnexa-api")
    monkeypatch.setattr(security.settings, "jwt_audience", "webnexa-clients")
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "iat": now - timedelta(minutes=10),
            "exp": now - timedelta(minutes=1),
            "iss": "webnexa-api",
            "aud": "webnexa-clients",
        },
        secret,
        algorithm="HS256",
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        security.decode_access_token(token)


@pytest.mark.parametrize("minutes", [4, 1441])
def test_jwt_lifetime_out_of_range_is_rejected(minutes):
    with pytest.raises(ValidationError):
        Settings(jwt_access_token_minutes=minutes)


@pytest.mark.parametrize("minutes", [5, 30, 1440])
def test_jwt_lifetime_valid_boundaries(minutes):
    assert Settings(jwt_access_token_minutes=minutes).jwt_access_token_minutes == minutes
