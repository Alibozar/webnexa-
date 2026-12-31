import pytest
from app.ledger import validate_journal_lines


def test_balanced_journal_entry_passes():
    assert validate_journal_lines([
        {"debit": 250000, "credit": 0},
        {"debit": 0, "credit": 250000},
    ]) == (250000, 250000)


@pytest.mark.parametrize("lines", [
    [{"debit": 10, "credit": 0}],
    [{"debit": 10, "credit": 0}, {"debit": 0, "credit": 9}],
    [{"debit": 0, "credit": 0}, {"debit": 5, "credit": 5}],
    [{"debit": -1, "credit": 0}, {"debit": 0, "credit": 1}],
])
def test_invalid_journal_lines_are_rejected(lines):
    with pytest.raises(ValueError):
        validate_journal_lines(lines)
