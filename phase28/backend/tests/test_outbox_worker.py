from datetime import datetime, timezone, timedelta
import pytest
from app.outbox_worker import OutboxWorker, WorkerConfig, ClaimedEvent, retry_delay

class Repo:
    def __init__(self, events=()):
        self.events=list(events); self.delivered=[]; self.failed=[]; self.recovered=0
    async def recover_expired(self, *, now, max_attempts): self.recovered+=1; return 2
    async def claim_pending(self, *, limit, lease_until):
        self.lease_until=lease_until; batch=self.events[:limit]; self.events=self.events[limit:]; return batch
    async def mark_delivered(self, event_id, response): self.delivered.append((event_id,dict(response)))
    async def mark_failed(self, event_id, error, *, retry_after, max_attempts):
        self.failed.append((event_id,error,retry_after,max_attempts))

def event(n, attempts=0): return ClaimedEvent(str(n),f"key-{n}",{"source_id":str(n)},attempts)

@pytest.mark.asyncio
async def test_worker_delivers_and_recovers_expired_events():
    now=datetime(2026,12,31,tzinfo=timezone.utc); repo=Repo([event(1)])
    result=await OutboxWorker(repository=repo,post=lambda p,k:{"id":101},clock=lambda:now).run_once()
    assert result=={"claimed":1,"delivered":1,"failed":0,"dead_lettered":0,"recovered":2}
    assert repo.delivered[0][0]=="1" and repo.lease_until==now+timedelta(seconds=120)

@pytest.mark.asyncio
async def test_worker_schedules_retry_with_same_idempotency_key():
    now=datetime(2026,12,31,tzinfo=timezone.utc); repo=Repo([event(2,attempts=1)]); seen=[]
    def post(payload,key): seen.append(key); raise TimeoutError("network timeout")
    result=await OutboxWorker(repository=repo,post=post,clock=lambda:now).run_once()
    assert result["failed"]==1 and seen==["key-2"]
    assert repo.failed[0][2]==now+timedelta(seconds=4)

@pytest.mark.asyncio
async def test_worker_dead_letters_at_attempt_limit():
    repo=Repo([event(3,attempts=11)])
    result=await OutboxWorker(repository=repo,post=lambda *a:(_ for _ in ()).throw(ValueError("bad"))).run_once()
    assert result["dead_lettered"]==1 and repo.failed[0][3]==12

@pytest.mark.asyncio
async def test_invalid_response_is_failure():
    result=await OutboxWorker(repository=Repo([event(4)]),post=lambda *a:{"status":"draft"}).run_once()
    assert result["failed"]==1

def test_retry_delay_is_exponential_and_bounded():
    assert retry_delay(1)==2 and retry_delay(2)==4 and retry_delay(20)==3600
    with pytest.raises(ValueError): retry_delay(0)

def test_worker_config_validation():
    with pytest.raises(ValueError): WorkerConfig(batch_size=0).validate()
