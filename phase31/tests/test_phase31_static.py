from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def test_postgres_compose_is_isolated():
    content = (ROOT / 'docker-compose.test.yml').read_text()
    assert 'webnexa_test' in content and '55432:5432' in content
def test_integration_suite_covers_core_risks():
    content = (ROOT / 'tests/test_postgres_outbox_integration.py').read_text()
    for token in ('test_two_workers_never_claim_same_event','test_lease_expiry_recovery','test_max_attempts_moves_to_dead_letter','test_idempotency_unique_constraint'):
        assert token in content
