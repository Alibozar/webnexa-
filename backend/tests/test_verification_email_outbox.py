import pytest
import pytest_asyncio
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


@pytest_asyncio.fixture
async def verification_outbox_sessions(monkeypatch):
    import os
    from sqlalchemy import delete
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from app.models.verification_email_outbox import VerificationEmailOutbox

    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is required for PostgreSQL integration tests")

    engine = create_async_engine(url, pool_pre_ping=True)
    async with engine.begin() as conn:
        await conn.run_sync(VerificationEmailOutbox.__table__.create, checkfirst=True)

    sessions = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr("app.db.SessionLocal", sessions)
    created_ids = []
    yield sessions, created_ids

    if created_ids:
        async with sessions() as db:
            await db.execute(
                delete(VerificationEmailOutbox).where(
                    VerificationEmailOutbox.id.in_(created_ids)
                )
            )
            await db.commit()
    await engine.dispose()


@pytest.mark.asyncio
async def test_verification_outbox_parallel_workers_claim_distinct_rows(verification_outbox_sessions):
    import asyncio
    from uuid import uuid4
    from app.models.verification_email_outbox import VerificationEmailOutbox
    from app.services.verification_outbox import _claim_one

    sessions, created_ids = verification_outbox_sessions
    ids = [uuid4(), uuid4()]
    created_ids.extend(ids)
    async with sessions() as db:
        db.add_all([
            VerificationEmailOutbox(
                id=row_id, recipient=f"{row_id}@example.test",
                token_ciphertext="encrypted-placeholder", status="queued",
            )
            for row_id in ids
        ])
        await db.commit()

    claims = await asyncio.gather(_claim_one(), _claim_one())
    assert all(claim is not None for claim in claims)
    assert {claim[0] for claim in claims} == set(ids)
    assert len({claim[1] for claim in claims}) == 2


@pytest.mark.asyncio
async def test_verification_outbox_expired_lease_reclaims_with_new_token(verification_outbox_sessions):
    from datetime import datetime, timedelta, timezone
    from uuid import uuid4
    from app.models.verification_email_outbox import VerificationEmailOutbox
    from app.services.verification_outbox import _claim_one, _finish_claim

    sessions, created_ids = verification_outbox_sessions
    row_id = uuid4()
    created_ids.append(row_id)
    async with sessions() as db:
        db.add(VerificationEmailOutbox(
            id=row_id, recipient="lease@example.test",
            token_ciphertext="encrypted-placeholder", status="queued",
        ))
        await db.commit()

    first = await _claim_one()
    assert first is not None and first[0] == row_id
    async with sessions() as db:
        row = await db.get(VerificationEmailOutbox, row_id)
        row.claimed_until = datetime.now(timezone.utc) - timedelta(seconds=1)
        await db.commit()

    second = await _claim_one()
    assert second is not None and second[0] == row_id
    assert second[1] != first[1]
    assert await _finish_claim(row_id, first[1], delivered=True) == "claim_lost"
    assert await _finish_claim(row_id, second[1], delivered=True) == "delivered"
