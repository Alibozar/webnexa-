def calculate_payroll(base_salary: int, bonus: int, other_deductions: int,
                     income_tax_bps: int, employer_contribution_bps: int) -> dict:
    values = (base_salary, bonus, other_deductions, income_tax_bps, employer_contribution_bps)
    if any(value < 0 for value in values):
        raise ValueError("Payroll inputs cannot be negative")
    if income_tax_bps > 10000 or employer_contribution_bps > 10000:
        raise ValueError("Rates must be between 0 and 100 percent")
    gross = base_salary + bonus
    income_tax = (gross * income_tax_bps + 5000) // 10000
    net = gross - income_tax - other_deductions
    if net < 0:
        raise ValueError("Deductions exceed gross pay")
    employer_contribution = (gross * employer_contribution_bps + 5000) // 10000
    return {"gross_pay": gross, "income_tax": income_tax, "net_pay": net,
            "employer_contribution": employer_contribution,
            "employer_total_cost": gross + employer_contribution}
