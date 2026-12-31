import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from app.database import Base
from app.models import LedgerAccount, OperationalPosting, JournalEntry
from app.operational_posting import create_operational_posting

@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(LedgerAccount(code="1000", name="Cash", account_type="asset", normal_balance="debit", currency="UZS"))
        session.commit()
        yield session

def kwargs():
    return dict(source_type="supplier_bill", source_id="B-100", event_type="bill_created",
        entry_number="OP-001", entry_date="2026-12-31", description="Supplier bill", currency="UZS",
        created_by="test@example.com", lines=[{"account_id": 1, "debit": 100, "credit": 0},
        {"account_id": 1, "debit": 0, "credit": 100}])

def test_first_request_persists_journal_and_idempotency_record(db):
    record, replayed = create_operational_posting(db, **kwargs())
    db.commit()
    assert not replayed
    assert db.get(JournalEntry, record.journal_entry_id) is not None
    assert db.scalar(select(OperationalPosting).where(OperationalPosting.id == record.id)) is not None

def test_identical_retry_returns_original_record(db):
    first, replayed = create_operational_posting(db, **kwargs()); db.commit()
    second, replayed = create_operational_posting(db, **kwargs())
    assert replayed and second.id == first.id
    assert db.scalar(select(JournalEntry).where(JournalEntry.entry_number == "OP-001")).id == first.journal_entry_id

def test_changed_payload_with_same_key_is_rejected(db):
    create_operational_posting(db, **kwargs()); db.commit()
    changed = kwargs(); changed["description"] = "Changed bill"
    with pytest.raises(ValueError):
        create_operational_posting(db, **changed)
