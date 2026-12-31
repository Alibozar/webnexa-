from datetime import datetime, timezone
import pytest
from app.customer_transaction_orchestration import (
    OutboxEvent, customer_event_key, enqueue_customer_posting,
    dispatch_pending_customer_events, outbox_schema_sql,
)


class Repo:
    def __init__(self):
        self.events = {}
        self.delivered = []
        self.failed = []
    def add(self, event):
        self.events[event.idempotency_key] = event
    def get_by_key(self, key):
        return self.events.get(key)
    def claim_pending(self, *, limit):
        return [e for e in self.events.values() if e.status in ("pending", "failed")][:limit]
    def mark_delivered(self, event_id, response):
        self.delivered.append((event_id, response))
    def mark_failed(self, event_id, error, *, retry_after):
        self.failed.append((event_id, error, retry_after))


def payload():
    return {"source_type":"customer_invoice","source_id":"42",
            "event_type":"invoice_recognized","event_version":1,
            "lines":[{"debit":900,"credit":0},{"debit":0,"credit":900}]}


def test_enqueue_persists_source_and_outbox_event():
    repo=Repo(); saved=[]
    event=enqueue_customer_posting(payload=payload(), event_id="evt-42",
                                   repository=repo, save_source=lambda:saved.append(True))
    assert saved == [True]
    assert event.idempotency_key == "customer_invoice:42:invoice_recognized:v1"
    assert repo.get_by_key(event.idempotency_key) == event


def test_duplicate_event_is_idempotent_and_does_not_resave_source():
    repo=Repo(); saved=[]
    first=enqueue_customer_posting(payload=payload(), event_id="evt-42",
        repository=repo, save_source=lambda:saved.append("first"))
    second=enqueue_customer_posting(payload=payload(), event_id="evt-43",
        repository=repo, save_source=lambda:saved.append("second"))
    assert first == second
    assert saved == ["first"]


def test_dispatch_marks_success():
    repo=Repo()
    enqueue_customer_posting(payload=payload(), event_id="evt-42",
                             repository=repo, save_source=lambda:None)
    result=dispatch_pending_customer_events(repository=repo,
        post=lambda body,key: {"id":77,"journal_entry_id":88})
    assert result == {"delivered":1,"failed":0}
    assert repo.delivered[0][1]["id"] == 77


def test_dispatch_records_failure_and_retry_time():
    repo=Repo()
    enqueue_customer_posting(payload=payload(), event_id="evt-42",
                             repository=repo, save_source=lambda:None)
    now=datetime(2026,12,31,tzinfo=timezone.utc)
    result=dispatch_pending_customer_events(repository=repo,
        post=lambda body,key: (_ for _ in ()).throw(TimeoutError("timeout")), now=now)
    assert result == {"delivered":0,"failed":1}
    assert repo.failed[0][2] > now
    assert "timeout" in repo.failed[0][1]


def test_invalid_payload_identity_and_limit_rejected():
    with pytest.raises(ValueError): customer_event_key({"source_type":"x"})
    with pytest.raises(ValueError):
        dispatch_pending_customer_events(repository=Repo(),post=lambda *a:{},limit=0)


def test_schema_has_unique_key_and_json_payload():
    sql=outbox_schema_sql()
    assert "idempotency_key VARCHAR(200) NOT NULL UNIQUE" in sql
    assert "payload JSONB NOT NULL" in sql
