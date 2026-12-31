"""Receivables/payables aging and balance calculations."""
from datetime import date
from collections import defaultdict

def aging_bucket(days: int) -> str:
    if days <= 0: return "current"
    if days <= 30: return "1_30"
    if days <= 60: return "31_60"
    if days <= 90: return "61_90"
    return "over_90"

def outstanding_amount(total: int, payments: list[int]) -> int:
    if total < 0 or any(x <= 0 for x in payments):
        raise ValueError("Amounts must be positive")
    paid=sum(payments)
    if paid > total: raise ValueError("Payments exceed document amount")
    return total-paid

def aging_report(documents: list[dict], as_of: str) -> dict:
    date.fromisoformat(as_of)
    totals=defaultdict(int); rows=[]
    for doc in documents:
        due=doc["due_date"]; days=max(0,(date.fromisoformat(as_of)-date.fromisoformat(due)).days)
        balance=outstanding_amount(int(doc["amount"]),[int(x) for x in doc.get("payments",[])])
        bucket=aging_bucket(days); totals[bucket]+=balance
        if balance: rows.append({**doc,"outstanding":balance,"days_overdue":days,"aging_bucket":bucket})
    return {"as_of":as_of,"documents":rows,"totals":dict(totals),"total_outstanding":sum(totals.values())}

def record_payment(total: int, existing_payments: list[int], payment: int) -> int:
    if payment <= 0: raise ValueError("Payment must be positive")
    return outstanding_amount(total,[*existing_payments,payment])
