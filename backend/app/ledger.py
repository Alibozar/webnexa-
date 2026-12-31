"""Pure validation helpers for the WEBNEXA double-entry ledger."""
from typing import Iterable


def validate_journal_lines(lines: Iterable[dict]) -> tuple[int, int]:
    rows = list(lines)
    if len(rows) < 2:
        raise ValueError("Journal entry requires at least two lines")
    debit = credit = 0
    for line in rows:
        d, c = int(line.get("debit", 0)), int(line.get("credit", 0))
        if d < 0 or c < 0 or (d > 0) == (c > 0):
            raise ValueError("Each line must have exactly one positive debit or credit")
        debit += d
        credit += c
    if debit <= 0 or debit != credit:
        raise ValueError("Journal entry is not balanced")
    return debit, credit
