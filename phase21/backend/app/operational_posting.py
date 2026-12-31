"""Phase 21: durable idempotency records for operational journal creation."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .models import OperationalPosting, JournalEntry, JournalLine
from .journal_controls import operational_idempotency_key, canonical_payload_fingerprint, assert_idempotency_reuse


def create_operational_posting(db: Session, *, source_type: str, source_id: str, event_type: str,
                               entry_number: str, entry_date: str, description: str, currency: str,
                               created_by: str, lines: list[dict], event_version: int = 1) -> tuple[OperationalPosting, bool]:
    """Create journal and idempotency record in one transaction; return (record, replayed).

    Caller owns the Session transaction boundary. A repeated identical request returns the
    original record; a changed payload using the same key raises ValueError.
    """
    key = operational_idempotency_key(source_type=source_type, source_id=str(source_id), event_type=event_type, event_version=event_version)
    payload = {"source_type": source_type, "source_id": source_id, "event_type": event_type,
               "event_version": event_version, "entry_number": entry_number, "entry_date": entry_date,
               "description": description, "currency": currency, "created_by": created_by, "lines": lines}
    fingerprint = canonical_payload_fingerprint(payload)
    existing = db.scalar(select(OperationalPosting).where(OperationalPosting.idempotency_key == key))
    if existing:
        assert_idempotency_reuse(stored_fingerprint=existing.payload_fingerprint, incoming_fingerprint=fingerprint)
        return existing, True

    entry = JournalEntry(entry_number=entry_number, entry_date=entry_date, description=description,
                         currency=currency, status="draft", created_by=created_by)
    db.add(entry)
    db.flush()
    for line in lines:
        db.add(JournalLine(journal_entry_id=entry.id, account_id=int(line["account_id"]),
                           description=line.get("description", ""), debit=int(line.get("debit", 0)),
                           credit=int(line.get("credit", 0)), currency=line.get("currency", currency)))
    record = OperationalPosting(idempotency_key=key, payload_fingerprint=fingerprint,
                                source_type=source_type, source_id=str(source_id), event_type=event_type,
                                journal_entry_id=entry.id, status="created")
    db.add(record)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(OperationalPosting).where(OperationalPosting.idempotency_key == key))
        if existing:
            assert_idempotency_reuse(stored_fingerprint=existing.payload_fingerprint, incoming_fingerprint=fingerprint)
            return existing, True
        raise
    return record, False
