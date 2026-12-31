import pytest
from app.accounting import calculate_payroll


def test_payroll_calculation_uses_basis_points_and_rounds_half_up():
    result = calculate_payroll(1_000_000, 100_000, 20_000, 1200, 1500)
    assert result == {"gross_pay": 1_100_000, "income_tax": 132_000,
                      "net_pay": 948_000, "employer_contribution": 165_000,
                      "employer_total_cost": 1_265_000}


def test_payroll_rejects_deductions_above_gross():
    with pytest.raises(ValueError, match="Deductions exceed"):
        calculate_payroll(100, 0, 101, 0, 0)


def test_payroll_rejects_rate_above_100_percent():
    with pytest.raises(ValueError, match="Rates"):
        calculate_payroll(100, 0, 0, 10001, 0)
