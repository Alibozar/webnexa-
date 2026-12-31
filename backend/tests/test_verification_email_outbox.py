import pytest
from app.core.config import settings
from app.services.verification_outbox import (
    decrypt_verification_token,
    encrypt_verification_token,
)


def test_verification_token_round_trip(monkeypatch):
    from cryptography.fernet import Fernet
    monkeypatch.setattr(settings, "verification_token_encryption_key", Fernet.generate_key().decode("ascii"))
    token = "single-use-test-token"
    ciphertext = encrypt_verification_token(token)
    assert token not in ciphertext
    assert decrypt_verification_token(ciphertext) == token


def test_verification_token_ciphertext_tampering_fails_closed(monkeypatch):
    from cryptography.fernet import Fernet
    monkeypatch.setattr(settings, "verification_token_encryption_key", Fernet.generate_key().decode("ascii"))
    ciphertext = encrypt_verification_token("single-use-test-token")
    altered = ciphertext[:-2] + ("AA" if ciphertext[-2:] != "AA" else "BB")
    with pytest.raises(RuntimeError, match="could not be decrypted"):
        decrypt_verification_token(altered)


def test_verification_token_requires_encryption_key(monkeypatch):
    monkeypatch.setattr(settings, "verification_token_encryption_key", "")
    with pytest.raises(RuntimeError, match="not configured"):
        encrypt_verification_token("token")
