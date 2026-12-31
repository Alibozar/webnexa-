from app.services.notification_verification import create_verification_token, token_digest

def test_verification_tokens_are_random_and_persist_as_digests():
    first = create_verification_token()
    second = create_verification_token()
    assert first != second
    assert token_digest(first) != first
    assert len(token_digest(first)) == 64

def test_same_token_has_stable_digest_for_lookup():
    token = create_verification_token()
    assert token_digest(token) == token_digest(token)
