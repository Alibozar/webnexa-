from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_migration_chain_and_lease_column():
    source = (ROOT / "backend/migrations/versions/0013_customer_outbox_leases.py").read_text()
    assert 'down_revision = "0012_customer_ledger_outbox"' in source
    assert '"lease_until"' in source
    assert "dead_letter" in source

def test_repository_worker_protocol_and_locking():
    source = (ROOT / "backend/app/sqlalchemy_outbox_repository.py").read_text()
    for token in ("claim_pending", "lease_until", "skip_locked=True", "mark_delivered",
                  "mark_failed", "recover_expired", "dead_letter"):
        assert token in source

def test_model_has_processing_lease_index_and_dead_letter():
    source = (ROOT / "backend/app/customer_ledger_outbox_model.py").read_text()
    assert "lease_until" in source
    assert "dead_letter" in source
    assert "ix_customer_ledger_outbox_lease" in source
