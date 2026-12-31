"""Unit tests for deterministic login-throttle key derivation.

Database atomicity and concurrent PostgreSQL behaviour are covered by a separate
integration-test requirement; these tests intentionally need no database.
"""
import pytest

from app.core.config import settings
from app.services.login_throttle import _digest, _keys


def test_digest_is_deterministic_and_hmac_secret_scoped(monkeypatch):
    monkeypatch.setattr(settings, "login_throttle_hmac_secret", "x" * 32)
    first = _digest("account:operator")
    assert first == _digest("account:operator")
    assert len(first) == 64
    monkeypatch.setattr(settings, "login_throttle_hmac_secret", "y" * 32)
    assert first != _digest("account:operator")


def test_keys_normalize_account_but_keep_ip_distinct(monkeypatch):
    monkeypatch.setattr(settings, "login_throttle_hmac_secret", "x" * 32)
    assert _keys(" Admin ", "192.0.2.10")[0] == _keys("admin", "192.0.2.10")[0]
    assert _keys("admin", "192.0.2.10")[1] != _keys("admin", "192.0.2.11")[1]
    assert _keys("admin", "192.0.2.10")[0] != _keys("admin", "192.0.2.10")[1]


def test_short_hmac_secret_fails_closed(monkeypatch):
    monkeypatch.setattr(settings, "login_throttle_hmac_secret", "too-short")
    with pytest.raises(RuntimeError, match="LOGIN_THROTTLE_HMAC_SECRET"):
        _digest("account:admin")
