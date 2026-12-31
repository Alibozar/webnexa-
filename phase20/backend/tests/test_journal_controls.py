import pytest
from app.journal_controls import (
    operational_idempotency_key, assert_period_open, build_reversal_lines,
    canonical_payload_fingerprint, assert_idempotency_reuse,
)


def test_idempotency_key_is_stable_and_event_scoped():
    a = operational_idempotency_key(source_type="invoice", source_id="42", event_type="issued")
    b = operational_idempotency_key(source_type="INVOICE", source_id="42", event_type="ISSUED")
    c = operational_idempotency_key(source_type="invoice", source_id="42", event_type="paid")
    assert a == b and a != c and len(a) == 64


def test_idempotency_key_rejects_missing_parts_and_bad_version():
    with pytest.raises(ValueError):
        operational_idempotency_key(source_type="", source_id="42", event_type="issued")
    with pytest.raises(ValueError):
        operational_idempotency_key(source_type="invoice", source_id="42", event_type="issued", event_version=0)


def test_period_guard():
    assert assert_period_open("2026-12-31", []) == "2026-12"
    with pytest.raises(ValueError, match="closed"):
        assert_period_open("2026-12-31", ["2026-12"])
    with pytest.raises(ValueError):
        assert_period_open("31-12-2026", [])


def test_reversal_swaps_debit_and_credit_without_mutation():
    original = [
        {"account_id": 10, "debit": 1200, "credit": 0, "currency": "UZS"},
        {"account_id": 20, "debit": 0, "credit": 1200, "currency": "UZS"},
    ]
    reversed_rows = build_reversal_lines(original)
    assert reversed_rows[0]["debit"] == 0 and reversed_rows[0]["credit"] == 1200
    assert reversed_rows[1]["debit"] == 1200 and reversed_rows[1]["credit"] == 0
    assert original[0]["debit"] == 1200


def test_reversal_rejects_unbalanced_or_invalid_entries():
    with pytest.raises(ValueError):
        build_reversal_lines([{"debit": 100, "credit": 0}])
    with pytest.raises(ValueError):
        build_reversal_lines([
            {"debit": 100, "credit": 0},
            {"debit": 0, "credit": 90},
        ])
    with pytest.raises(ValueError):
        build_reversal_lines([
            {"debit": 100, "credit": 100},
            {"debit": 0, "credit": 100},
        ])


def test_payload_fingerprint_and_reuse_guard():
    first = canonical_payload_fingerprint({"amount": 100, "currency": "UZS"})
    same = canonical_payload_fingerprint({"currency": "UZS", "amount": 100})
    changed = canonical_payload_fingerprint({"amount": 101, "currency": "UZS"})
    assert first == same and first != changed
    assert_idempotency_reuse(stored_fingerprint=first, incoming_fingerprint=same)
    with pytest.raises(ValueError, match="different payload"):
        assert_idempotency_reuse(stored_fingerprint=first, incoming_fingerprint=changed)
