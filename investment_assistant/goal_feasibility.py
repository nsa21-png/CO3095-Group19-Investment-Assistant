"""RHEMA-08: check whether a financial goal is realistic."""

import math

from investment_assistant.goals import MAX_YEARS
from investment_assistant.validation import check_amount

MONTHS_PER_YEAR = 12
MAX_GROWTH_RATE = 20
# Investments can fall, so money needed sooner than this is safer in savings.
MIN_INVESTING_YEARS = 5


def goal_feasibility(goal, monthly, affordable, rate):
    """Check whether a goal can be reached by its deadline.

    Money is added at the end of each month. Growth is only an estimate.
    Each goal is checked on its own, as if it were the only one.

    Args:
        goal: A goal made by add_goal, with its target, saved and years.
        monthly: Planned saving each month in pounds.
        affordable: The most that could be saved each month in pounds.
        rate: Expected yearly growth as a percentage, from 0 to 20.

    Returns:
        A dictionary with these keys:
        status: on track, save more, extend deadline or unrealistic.
        projected: What the plan would be worth at the deadline.
        monthly_needed: The least to save each month to meet the deadline.
        years_needed: The deadline to aim for. It is later if the status is
            extend deadline, and None if the status is unrealistic.
        warning: A message if investing is risky for this goal, or empty.

    Raises:
        ValueError: If a value is not allowed.
    """
    check_amount("Monthly saving", monthly)
    check_amount("Affordable saving", affordable)
    check_amount("Growth rate", rate)
    if rate > MAX_GROWTH_RATE:
        raise ValueError("Growth rate must be from 0 to 20.")
    if monthly > affordable:
        raise ValueError("Monthly saving is more than you can afford.")

    # Work out the value at the deadline, and what £1 a month would add.
    target = goal["target"]
    growth = (1 + rate / 100) ** (1 / MONTHS_PER_YEAR)
    projected = goal["saved"]
    one_pound = 0
    for _ in range(goal["years"] * MONTHS_PER_YEAR):
        projected = projected * growth + monthly
        one_pound = one_pound * growth + 1
    projected = round(projected, 2)

    # Share the shortfall over the months, rounded up to a whole penny.
    needed = max(0, monthly + (target - projected) / one_pound)
    needed = math.ceil(round(needed * 100, 6)) / 100

    years_needed = goal["years"]
    if projected >= target:
        status = "on track"
    elif needed <= affordable:
        status = "save more"
    else:
        # See how long it takes when saving as much as possible.
        total = goal["saved"]
        months = 0
        while total < target and months < MAX_YEARS * MONTHS_PER_YEAR:
            # Rounded so that tiny decimal errors do not add a month.
            total = round(total * growth + affordable, 6)
            months += 1
        if total >= target:
            status = "extend deadline"
            years_needed = math.ceil(months / MONTHS_PER_YEAR)
        else:
            status = "unrealistic"
            years_needed = None

    warning = ""
    if goal["years"] < MIN_INVESTING_YEARS and rate > 0:
        warning = "Money needed within 5 years is usually safer in savings."

    return {"status": status, "projected": projected,
            "monthly_needed": needed, "years_needed": years_needed,
            "warning": warning}
