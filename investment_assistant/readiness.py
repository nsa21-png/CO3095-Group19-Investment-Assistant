"""RHEMA-09: check whether an investor is ready to invest.

The limits are simplified project rules, not financial advice.
"""

from investment_assistant.validation import check_amount, check_whole

MONTHS_PER_YEAR = 12
MAX_YEARS = 60
MIN_INVESTING_YEARS = 5
# Months of expenses to keep in savings for emergencies.
MIN_MONTHS_KEPT = 3
GOOD_MONTHS_KEPT = 6


def check_readiness(profile, goals, debt, amount, years):
    """Check whether an investor is ready to invest some of their savings.

    Args:
        profile: The investor profile, with income, expenses and savings.
        goals: The list of financial goals. The amounts saved for them are
            counted as part of the savings in the profile.
        debt: High-interest debt in pounds, such as credit cards.
        amount: Amount to invest from the savings in pounds, above zero.
        years: Whole years until the money is needed, from 0 to 60.

    Returns:
        A dictionary with these keys:
        status: not ready (there are problems), nearly ready (there are
            only warnings) or ready.
        problems: Things to fix before investing.
        warnings: Things that would make investing safer.
        safe_amount: The most to invest while keeping 6 months of expenses
            and the money for goals that are less than 5 years away.

    Raises:
        ValueError: If a value is not allowed.
    """
    check_amount("Debt", debt)
    check_amount("Amount to invest", amount)
    check_whole("Years", years, 0, MAX_YEARS)
    if amount == 0:
        raise ValueError("Amount to invest must be above zero.")
    if amount > profile.savings:
        raise ValueError("You cannot invest more than your savings.")

    # Money for goals that are close should not be invested.
    needed_soon = 0
    for goal in goals:
        if goal["years"] < MIN_INVESTING_YEARS:
            needed_soon += goal["saved"]
    available = profile.savings - needed_soon
    expenses = profile.monthly_expenses
    minimum = round(MIN_MONTHS_KEPT * expenses, 2)
    safer = round(GOOD_MONTHS_KEPT * expenses, 2)
    spare = round(profile.annual_income / MONTHS_PER_YEAR - expenses, 2)
    kept = round(available - amount, 2)

    problems = []
    warnings = []
    if spare < 0:
        problems.append("You spend more than you earn.")
    if debt > 0:
        problems.append("Pay off your high-interest debt first.")
    if kept < minimum:
        problems.append("Keep 3 months of expenses, plus money for goals.")
    elif kept < safer:
        warnings.append("Keeping 6 months of expenses would be safer.")
    if years < MIN_INVESTING_YEARS:
        problems.append("You may need this money within 5 years.")

    if problems:
        status = "not ready"
    elif warnings:
        status = "nearly ready"
    else:
        status = "ready"

    return {"status": status, "problems": problems, "warnings": warnings,
            "safe_amount": max(0, round(available - safer, 2))}
