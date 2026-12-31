import pytest
from unittest.mock import AsyncMock, MagicMock
from app.sqlalchemy_outbox_repository import SqlAlchemyOutboxRepository
from app.customer_transaction_orchestration import OutboxEvent

@pytest.mark.asyncio
async def test_add_flushes_event_to_session():
    session=MagicMock(); session.flush=AsyncMock()
    repo=SqlAlchemyOutboxRepository(session)
    event=OutboxEvent("evt-1","customer_invoice:1:invoice_recognized:v1",
                      "invoice_recognized",{"source_id":"1"})
    await repo.add(event)
    session.add.assert_called_once()
    row=session.add.call_args.args[0]
    assert row.event_id == "evt-1" and row.idempotency_key == event.idempotency_key
    session.flush.assert_awaited_once()

@pytest.mark.asyncio
async def test_get_by_key_returns_contract_event():
    session=MagicMock()
    row=MagicMock(event_id="evt-2",idempotency_key="k",event_type="receipt_recognized",
                  payload={"amount":20},status="pending",attempts=0)
    session.scalar=AsyncMock(return_value=row)
    event=await SqlAlchemyOutboxRepository(session).get_by_key("k")
    assert event.event_id == "evt-2" and event.payload == {"amount":20}

@pytest.mark.asyncio
async def test_mark_delivered_updates_status_and_response():
    session=MagicMock(); row=MagicMock()
    session.get=AsyncMock(return_value=row); session.flush=AsyncMock()
    await SqlAlchemyOutboxRepository(session).mark_delivered("evt",{"id":7})
    assert row.status == "delivered" and row.response == {"id":7}
    assert row.delivered_at is not None
    session.flush.assert_awaited_once()

@pytest.mark.asyncio
async def test_mark_failed_truncates_error_and_sets_retry():
    from datetime import datetime, timezone
    session=MagicMock(); row=MagicMock()
    session.get=AsyncMock(return_value=row); session.flush=AsyncMock()
    retry=datetime(2027,1,1,tzinfo=timezone.utc)
    await SqlAlchemyOutboxRepository(session).mark_failed("evt","x"*600,retry_after=retry)
    assert row.status == "failed" and len(row.last_error) == 500
    assert row.retry_after == retry

@pytest.mark.asyncio
async def test_missing_event_raises_lookup_error():
    session=MagicMock(); session.get=AsyncMock(return_value=None)
    with pytest.raises(LookupError):
        await SqlAlchemyOutboxRepository(session).mark_delivered("missing",{"id":1})
