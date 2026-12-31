from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQ = (ROOT.parent / "phase31/requirements-test.txt").read_text()
TEST = (ROOT.parent / "phase32/tests/test_phase32_ci.py").read_text()

def test_async_sqlalchemy_dependency_is_installed():
    assert "SQLAlchemy[asyncio]" in REQ
    assert "greenlet" in REQ

def test_phase32_test_resolves_workflow_from_repository_root():
    assert 'ROOT.parent / ".github/workflows/phase32-postgres-outbox-ci.yml"' in TEST
