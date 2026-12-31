from collections import defaultdict
from datetime import date

def in_date_range(value: str | None, start: date | None, end: date | None) -> bool:
    if not value:
        return start is None and end is None
    try:
        parsed = date.fromisoformat(value[:10])
    except (TypeError, ValueError):
        return False
    return (start is None or parsed >= start) and (end is None or parsed <= end)

def currency_totals(rows, amount_key="amount", currency_key="currency"):
    totals = defaultdict(lambda: {"count": 0, "amount": 0})
    for row in rows:
        currency = (getattr(row, currency_key, None) or "UNK").upper()
        totals[currency]["count"] += 1
        totals[currency]["amount"] += int(getattr(row, amount_key, 0) or 0)
    return [{"currency": key, **value} for key, value in sorted(totals.items())]

def sales_pipeline(deals):
    grouped = defaultdict(lambda: {"count": 0, "amount": 0, "weighted_amount": 0})
    for deal in deals:
        key = ((deal.stage or "unknown").lower(), (deal.currency or "UNK").upper())
        grouped[key]["count"] += 1
        grouped[key]["amount"] += int(deal.amount or 0)
        grouped[key]["weighted_amount"] += round(int(deal.amount or 0) * max(0, min(100, int(deal.probability or 0))) / 100)
    return [{"stage": stage, "currency": currency, **value}
            for (stage, currency), value in sorted(grouped.items())]

def staff_task_metrics(users, tasks, today: date):
    result = []
    for user in users:
        assigned = [task for task in tasks if task.assignee_id == user.id]
        done = sum(1 for task in assigned if task.status == "done")
        overdue = sum(1 for task in assigned if task.status != "done" and task.due_date and task.due_date < today.isoformat())
        result.append({"user_id": user.id, "name": user.full_name, "role": user.role,
                       "assigned": len(assigned), "completed": done, "overdue": overdue})
    return sorted(result, key=lambda item: (item["overdue"], item["assigned"]), reverse=True)
