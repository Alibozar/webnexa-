"""Opt-in PostgreSQL integration tests for Phase 29 outbox repository."""
import asyncio, os, uuid
from datetime import datetime, timedelta, timezone
import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
DATABASE_URL = os.getenv('WEBNEXA_TEST_DATABASE_URL')
pytestmark = pytest.mark.skipif(not DATABASE_URL, reason='set WEBNEXA_TEST_DATABASE_URL to a disposable PostgreSQL database')
from backend.app.customer_ledger_outbox_model import Base, CustomerLedgerOutbox
from backend.app.sqlalchemy_outbox_repository import SqlAlchemyOutboxRepository
@pytest.fixture
async def session_factory():
    engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
async def insert_event(factory, key=None):
    event_id = str(uuid.uuid4())
    async with factory() as session:
        async with session.begin(): session.add(CustomerLedgerOutbox(event_id=event_id,idempotency_key=key or str(uuid.uuid4()),event_type='customer.invoice.created',payload={'invoice_id':event_id},status='pending',attempts=0))
    return event_id
async def test_idempotency_unique_constraint(session_factory):
    key='same-key-'+str(uuid.uuid4()); await insert_event(session_factory,key)
    with pytest.raises(Exception): await insert_event(session_factory,key)
async def test_two_workers_never_claim_same_event(session_factory):
    ids=[await insert_event(session_factory) for _ in range(12)]
    lease=datetime.now(timezone.utc)+timedelta(seconds=60)
    async def claim():
        async with session_factory() as session:
            async with session.begin(): return await SqlAlchemyOutboxRepository(session).claim_pending(limit=12,lease_until=lease)
    left,right=await asyncio.gather(claim(),claim())
    a={x.event_id for x in left}; b={x.event_id for x in right}
    assert a.isdisjoint(b) and a|b==set(ids)
async def test_lease_expiry_recovery(session_factory):
    event_id=await insert_event(session_factory); past=datetime.now(timezone.utc)-timedelta(seconds=5)
    async with session_factory() as session:
        async with session.begin():
            row=await session.get(CustomerLedgerOutbox,event_id); row.status,row.attempts,row.lease_until='processing',1,past
    async with session_factory() as session:
        async with session.begin():
            recovered=await SqlAlchemyOutboxRepository(session).recover_expired(now=datetime.now(timezone.utc),max_attempts=4)
            assert recovered==1
    async with session_factory() as session:
        row=await session.get(CustomerLedgerOutbox,event_id); assert row.status=='failed' and row.lease_until is None
async def test_max_attempts_moves_to_dead_letter(session_factory):
    event_id=await insert_event(session_factory)
    async with session_factory() as session:
        async with session.begin():
            row=await session.get(CustomerLedgerOutbox,event_id); row.status,row.attempts='processing',4
            await SqlAlchemyOutboxRepository(session).mark_failed(event_id,'retry limit',retry_after=datetime.now(timezone.utc),max_attempts=4)
    async with session_factory() as session:
        row=await session.get(CustomerLedgerOutbox,event_id); assert row.status=='dead_letter'
async def test_delivery_clears_lease(session_factory):
    event_id=await insert_event(session_factory)
    async with session_factory() as session:
        async with session.begin():
            row=await session.get(CustomerLedgerOutbox,event_id); row.status,row.lease_until='processing',datetime.now(timezone.utc)+timedelta(seconds=30)
            await SqlAlchemyOutboxRepository(session).mark_delivered(event_id,{'journal_entry_id':'je-1'})
    async with session_factory() as session:
        row=await session.get(CustomerLedgerOutbox,event_id); assert row.status=='delivered' and row.lease_until is None and row.response['journal_entry_id']=='je-1'
