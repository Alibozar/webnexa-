from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT.parent / ".github/workflows/phase32-postgres-outbox-ci.yml").read_text()

def test_ci_uses_disposable_postgres_service():
    assert "image: postgres:16" in WORKFLOW
    assert "POSTGRES_DB: webnexa_test" in WORKFLOW
    assert "127.0.0.1:5432/webnexa_test" in WORKFLOW

def test_ci_runs_real_postgres_integration_suite():
    assert "phase31/tests" in WORKFLOW
    assert "WEBNEXA_TEST_DATABASE_URL" in WORKFLOW
    assert "--asyncio-mode=auto" in WORKFLOW
    assert "PYTHONPATH: phase29" in WORKFLOW
