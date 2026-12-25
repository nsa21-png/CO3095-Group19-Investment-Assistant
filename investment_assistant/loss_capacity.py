"""RHEMA-03: capacity for loss assessment.

The thresholds are simplified project rules, not financial advice.
"""

import math

from investment_assistant.validation import check_amount, check_whole

MONTHS_PER_YEAR = 12
MAX_YEARS = 60
MIN_MONTHS_COVERED = 3
GOOD_MONTHS_COVERED = 6
GOOD_SPARE_SHARE = 0.2
MIN_INVESTING_YEARS = 5
LONG_INVESTING_YEARS = 10
MIN_MEDIUM_POINTS = 4
MIN_HIGH_POINTS = 7


def assess_capacity(annual_income, monthly_expenses, savings, debt, years):
    """Assess how much loss an investor can afford.

    Savings, spare income, debt and time each earn 0 to 2 points. Capacity
    is always low if the investor overspends, has under 3 months of
    expenses saved, or needs the money within 5 years.

    Args:
        annual_income: Yearly income after tax, in pounds.
        monthly_expenses: Monthly spending in pounds.
        savings: Savings in pounds.
        debt: Money owed, not counting a mortgage, in pounds.
        years: Whole years until the money is needed, from 0 to 60.

    Returns:
        A dictionary with level (low, medium or high), points (0 to 8) and
        months_covered, which is infinite when there are no expenses.

    Raises:
        ValueError: If a value is not a number or is outside its range.
    """
    for label, value in (("Annual income", annual_income),
                         ("Monthly expenses", monthly_expenses),
                         ("Savings", savings), ("Debt", debt)):
        check_amount(label, value)
    check_whole("Years", years, 0, MAX_YEARS)

    monthly_income = annual_income / MONTHS_PER_YEAR
    spare = monthly_income - monthly_expenses
    months = savings / monthly_expenses if monthly_expenses else math.inf

    points = 0
    if months >= GOOD_MONTHS_COVERED:
        points += 2
    elif months >= MIN_MONTHS_COVERED:
        points += 1
    if spare > 0:
        points += 2 if spare >= GOOD_SPARE_SHARE * monthly_income else 1
    if debt == 0:
        points += 2
    elif debt <= savings:
        points += 1
    if years >= LONG_INVESTING_YEARS:
        points += 2
    elif years >= MIN_INVESTING_YEARS:
        points += 1

    if (spare < 0 or months < MIN_MONTHS_COVERED
            or years < MIN_INVESTING_YEARS or points < MIN_MEDIUM_POINTS):
        level = "low"
    elif points < MIN_HIGH_POINTS:
        level = "medium"
    else:
        level = "high"

    return {"level": level, "points": points,
            "months_covered": round(months, 1)}
