from datetime import date
from types import SimpleNamespace

from app.analytics import in_date_range, currency_totals, sales_pipeline, staff_task_metrics


def test_date_range_filters_iso_dates_and_rejects_invalid_values():
    assert in_date_range("2026-12-15T12:00:00+00:00", date(2026, 12, 1), date(2026, 12, 31))
    assert not in_date_range("not-a-date", date(2026, 12, 1), date(2026, 12, 31))
    assert not in_date_range("2026-11-30", date(2026, 12, 1), None)


def test_currency_totals_never_combines_currencies():
    rows = [SimpleNamespace(amount=100, currency="UZS"),
            SimpleNamespace(amount=25, currency="USD"),
            SimpleNamespace(amount=50, currency="UZS")]
    result = currency_totals(rows)
    assert result == [{"currency": "USD", "count": 1, "amount": 25},
                      {"currency": "UZS", "count": 2, "amount": 150}]


def test_sales_pipeline_calculates_probability_weighted_value_per_currency():
    rows = [SimpleNamespace(stage="proposal", currency="USD", amount=100, probability=50),
            SimpleNamespace(stage="proposal", currency="UZS", amount=1000, probability=20)]
    result = sales_pipeline(rows)
    assert result[0]["currency"] == "USD"
    assert result[0]["weighted_amount"] == 50
    assert result[1]["currency"] == "UZS"
    assert result[1]["weighted_amount"] == 200


def test_staff_workload_is_operational_count_only():
    users = [SimpleNamespace(id=1, full_name="Sales One", role="sales")]
    tasks = [SimpleNamespace(assignee_id=1, status="todo", due_date="2026-12-01"),
             SimpleNamespace(assignee_id=1, status="done", due_date="2026-12-01")]
    result = staff_task_metrics(users, tasks, date(2026, 12, 31))
    assert result == [{"user_id": 1, "name": "Sales One", "role": "sales",
                       "assigned": 2, "completed": 1, "overdue": 1}]
