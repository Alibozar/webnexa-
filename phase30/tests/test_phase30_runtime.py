import asyncio
import unittest
from backend.app.outbox_runtime import OutboxRuntime, RuntimeConfig
class Worker:
    def __init__(self): self.calls = 0
    async def run_once(self): self.calls += 1; return {"claimed": 0, "recovered": 0}
class RuntimeTests(unittest.IsolatedAsyncioTestCase):
    async def test_runtime_stops_cleanly(self):
        worker=Worker(); runtime=OutboxRuntime(worker, config=RuntimeConfig(0.01,0.02)); runtime.start(); await asyncio.sleep(0.03); await runtime.stop(); self.assertGreaterEqual(worker.calls,1); self.assertFalse(runtime.running)
    async def test_duplicate_start_rejected(self):
        runtime=OutboxRuntime(Worker(), config=RuntimeConfig(0.01,0.02)); runtime.start()
        with self.assertRaises(RuntimeError): runtime.start()
        await runtime.stop()
    async def test_config_validation(self):
        with self.assertRaises(ValueError): RuntimeConfig(0,1).validate()
if __name__ == "__main__": unittest.main()
