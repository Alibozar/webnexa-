import pytest
from app.core.security import hash_password,verify_password
def test_password_hash_is_not_plaintext_and_verifies():
    password="A-very-strong-test-password-2026!"; hashed=hash_password(password)
    assert hashed!=password and verify_password(password,hashed) and not verify_password("wrong-password",hashed)
def test_short_password_is_rejected():
    with pytest.raises(ValueError): hash_password("short")
