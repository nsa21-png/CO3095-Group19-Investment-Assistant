"""Investment calculators for the Financial Investment Assistant."""

MIN_RATE = -100.0
MAX_RATE = 100.0
MAX_YEARS = 60
MONTHS_PER_YEAR = 12
MAX_FEE = 10.0
LOW_IMPACT = 5.0
HIGH_IMPACT = 15.0
MIN_PLATFORMS = 2
MAX_PLATFORMS = 10
MAX_SALES = 20
# Capital Gains Tax for 6 April 2026 to 5 April 2027, from
# https://www.gov.uk/capital-gains-tax/rates
CGT_ALLOWANCE = 3000
BASIC_RATE_BAND = 37700
CGT_BASIC_RATE = 18
CGT_HIGHER_RATE = 24
MAX_DIVIDENDS = 50
# Dividend tax for the same tax year, from
# https://www.gov.uk/tax-on-dividends and
# https://www.gov.uk/income-tax-rates
DIVIDEND_ALLOWANCE = 500
PERSONAL_ALLOWANCE = 12570
TAPER_START = 100000
TAPER_END = 125140
# Top of each band in taxable income, and its tax rate on dividends.
DIVIDEND_BANDS = [(BASIC_RATE_BAND, 10.75), (TAPER_END, 35.75),
                  (float("inf"), 39.35)]
MIN_AGE = 18
MAX_RETIREMENT_AGE = 75
PLAN_TO_AGE = 90
# State Pension age if born from 6 March 1961 to 5 April 1977, from
# https://www.gov.uk/government/publications/state-pension-age-timetable
STATE_PENSION_AGE = 67
# Rounding to pennies each month can move a comparison by a few pence.
SMALL_DIFFERENCE = 1
MIN_DRIP_MONTHS = 2
MAX_DRIP_MONTHS = 60
MAX_FALL = 90


def project_growth(lump_sum, monthly_contribution, annual_rate, years,
                   pay_at_start=False):
    """NED-01: Project how a lump sum and contributions could grow.

    Growth is compounded monthly at the rate that gives annual_rate over
    a full year.

    Args:
        lump_sum: Amount invested today, in pounds.
        monthly_contribution: Amount added each month, in pounds.
        annual_rate: Expected yearly growth, as a percentage.
        years: Whole number of years, from 1 to 60.
        pay_at_start: True if contributions are paid at the start of each
            month, False if they are paid at the end.

    Returns:
        A dictionary with the final value, total paid in, growth, outcome
        ("gain", "loss" or "no change") and the balance after each year.

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if lump_sum < 0:
        raise ValueError("Lump sum cannot be negative.")
    if monthly_contribution < 0:
        raise ValueError("Monthly contribution cannot be negative.")
    if lump_sum == 0 and monthly_contribution == 0:
        raise ValueError("Enter a lump sum or a monthly contribution.")
    if annual_rate <= MIN_RATE or annual_rate > MAX_RATE:
        raise ValueError("Annual rate must be above -100 and up to 100.")
    if years < 1 or years > MAX_YEARS:
        raise ValueError("Years must be from 1 to 60.")

    monthly_growth = (1 + annual_rate / 100) ** (1 / MONTHS_PER_YEAR)
    balance = lump_sum
    yearly_balances = []
    for _ in range(years):
        for _ in range(MONTHS_PER_YEAR):
            if pay_at_start:
                balance = (balance + monthly_contribution) * monthly_growth
            else:
                balance = balance * monthly_growth + monthly_contribution
        yearly_balances.append(round(balance, 2))

    total_paid_in = round(
        lump_sum + monthly_contribution * MONTHS_PER_YEAR * years, 2)
    final_value = yearly_balances[-1]
    growth = round(final_value - total_paid_in, 2)
    if growth > 0:
        outcome = "gain"
    elif growth < 0:
        outcome = "loss"
    else:
        outcome = "no change"

    return {
        "final_value": final_value,
        "total_paid_in": total_paid_in,
        "growth": growth,
        "outcome": outcome,
        "yearly_balances": yearly_balances,
    }


def fee_impact(lump_sum, monthly_contribution, annual_rate, years,
               annual_fee, other_fee):
    """NED-02: Show how fees reduce returns and which fee costs less.

    A fee is taken from the balance as a percentage each year, spread
    evenly over the months. Contributions are paid at the end of the month.

    Args:
        lump_sum: Amount invested today, in pounds.
        monthly_contribution: Amount added each month, in pounds.
        annual_rate: Expected yearly growth before fees, as a percentage.
        years: Whole number of years, from 1 to 60.
        annual_fee: Yearly fee of the current option, as a percentage.
        other_fee: Yearly fee of the option to compare, as a percentage.

    Returns:
        A dictionary with the final value without fees and with each fee,
        the fee cost in pounds and as a percentage, the impact ("none",
        "low", "medium" or "high"), the cheaper option, the saving from
        choosing it and the fee cost built up by the end of each year.

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if annual_fee < 0 or annual_fee > MAX_FEE:
        raise ValueError("Annual fee must be from 0 to 10.")
    if other_fee < 0 or other_fee > MAX_FEE:
        raise ValueError("Other fee must be from 0 to 10.")

    no_fee = project_growth(
        lump_sum, monthly_contribution, annual_rate, years)
    current = project_growth(
        lump_sum, monthly_contribution,
        rate_after_fee(annual_rate, annual_fee), years)
    other = project_growth(
        lump_sum, monthly_contribution,
        rate_after_fee(annual_rate, other_fee), years)

    yearly_costs = []
    for year in range(years):
        cost = (no_fee["yearly_balances"][year]
                - current["yearly_balances"][year])
        yearly_costs.append(round(cost, 2))

    fee_cost = yearly_costs[-1]
    cost_percent = 0.0
    if no_fee["final_value"] > 0:
        cost_percent = round(fee_cost / no_fee["final_value"] * 100, 2)
    if cost_percent == 0:
        impact = "none"
    elif cost_percent < LOW_IMPACT:
        impact = "low"
    elif cost_percent < HIGH_IMPACT:
        impact = "medium"
    else:
        impact = "high"

    if annual_fee < other_fee:
        cheaper_option = "current"
    elif annual_fee > other_fee:
        cheaper_option = "other"
    else:
        cheaper_option = "same"

    return {
        "value_without_fees": no_fee["final_value"],
        "value_with_fee": current["final_value"],
        "value_with_other_fee": other["final_value"],
        "fee_cost": fee_cost,
        "cost_percent": cost_percent,
        "impact": impact,
        "cheaper_option": cheaper_option,
        "saving": round(
            abs(current["final_value"] - other["final_value"]), 2),
        "yearly_costs": yearly_costs,
    }


def rate_after_fee(annual_rate, annual_fee):
    """Return the yearly growth rate left after a yearly fee."""
    return ((1 + annual_rate / 100) * (1 - annual_fee / 100) - 1) * 100


def calculate_returns(amount_invested, yearly_values, inflation_rate):
    """NED-03: Calculate total, annualised and real returns.

    The amount is invested once, with nothing added or taken out later.

    Args:
        amount_invested: Amount paid in at the start, in pounds.
        yearly_values: Value of the investment at the end of each year,
            in pounds, for 1 to 60 years.
        inflation_rate: Average yearly inflation, as a percentage.

    Returns:
        A dictionary with the total, annualised, real annualised and real
        total returns and each year's return, all as percentages, and the
        outcome ("ahead of inflation", "behind inflation" or "level with
        inflation").

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    years = len(yearly_values)
    if amount_invested <= 0:
        raise ValueError("Amount invested must be above 0.")
    if years < 1 or years > MAX_YEARS:
        raise ValueError("Enter values for 1 to 60 years.")
    if inflation_rate <= MIN_RATE or inflation_rate > MAX_RATE:
        raise ValueError("Inflation must be above -100 and up to 100.")

    yearly_returns = []
    previous = amount_invested
    for value in yearly_values:
        if value < 0:
            raise ValueError("Yearly values cannot be negative.")
        if previous > 0:
            yearly_returns.append(round((value / previous - 1) * 100, 2))
        else:
            yearly_returns.append(0.0)
        previous = value

    total_growth = yearly_values[-1] / amount_invested
    annual_growth = total_growth ** (1 / years)
    price_growth = 1 + inflation_rate / 100
    real_annualised = round((annual_growth / price_growth - 1) * 100, 2)
    if real_annualised > 0:
        outcome = "ahead of inflation"
    elif real_annualised < 0:
        outcome = "behind inflation"
    else:
        outcome = "level with inflation"

    return {
        "total_return": round((total_growth - 1) * 100, 2),
        "annualised_return": round((annual_growth - 1) * 100, 2),
        "real_annualised_return": real_annualised,
        "real_total_return": round(
            (total_growth / price_growth ** years - 1) * 100, 2),
        "yearly_returns": yearly_returns,
        "outcome": outcome,
    }


def compare_platform_costs(balance, trades, platforms):
    """NED-04: Compare the yearly costs of investment platforms.

    The user types in each platform's charges, so no real prices are
    stored. The percentage fee is worked out on today's balance.

    Args:
        balance: Amount held on the platform, in pounds.
        trades: Number of trades made in a year.
        platforms: List of 2 to 10 platforms. Each one is a tuple of name,
            yearly percentage fee, flat yearly fee in pounds, cost of one
            trade in pounds, and the most the percentage fee can come to
            in a year in pounds (0 if there is no cap).

    Returns:
        A dictionary with the (name, yearly cost) pairs from cheapest to
        dearest, the name of the cheapest platform, the yearly saving
        compared with the dearest one, and the outcome ("one cheapest",
        "joint cheapest" or "same cost").

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if balance <= 0:
        raise ValueError("Balance must be above 0.")
    if trades < 0:
        raise ValueError("Trades cannot be negative.")
    if len(platforms) < MIN_PLATFORMS or len(platforms) > MAX_PLATFORMS:
        raise ValueError("Compare 2 to 10 platforms.")

    costs = []
    for name, percent_fee, flat_fee, trade_fee, fee_cap in platforms:
        if min(percent_fee, flat_fee, trade_fee, fee_cap) < 0:
            raise ValueError("Platform fees cannot be negative.")
        if percent_fee > MAX_FEE:
            raise ValueError("Percentage fee must be from 0 to 10.")
        holding_cost = balance * percent_fee / 100
        if fee_cap > 0 and holding_cost > fee_cap:
            holding_cost = fee_cap
        costs.append(
            (name, round(holding_cost + flat_fee + trade_fee * trades, 2)))

    costs.sort(key=lambda platform: platform[1])
    saving = round(costs[-1][1] - costs[0][1], 2)
    if saving == 0:
        outcome = "same cost"
    elif costs[0][1] == costs[1][1]:
        outcome = "joint cheapest"
    else:
        outcome = "one cheapest"

    return {
        "costs": costs,
        "cheapest": costs[0][0],
        "saving": saving,
        "outcome": outcome,
    }


def estimate_capital_gains_tax(sales, taxable_income):
    """NED-05: Estimate Capital Gains Tax on one tax year's sales.

    Uses the 2026 to 2027 rates for a UK resident selling investments held
    outside an ISA or pension. Losses made in the same year are taken off
    the gains. Losses from earlier years are not included.

    Args:
        sales: List of 1 to 20 sales. Each one is a tuple of the amount
            received after selling fees and the amount paid including
            buying costs, both in pounds.
        taxable_income: Income for the year after the Personal Allowance,
            in pounds.

    Returns:
        A dictionary with the total gains, the total losses, the net gain,
        the taxable gain, the parts of it taxed at 18% and 24%, the tax, the
        tax-free allowance left and the outcome ("no gain", "within
        allowance", "basic rate", "higher rate" or "both rates").

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if len(sales) < 1 or len(sales) > MAX_SALES:
        raise ValueError("Enter from 1 to 20 sales.")
    if taxable_income < 0:
        raise ValueError("Taxable income cannot be negative.")

    gains = 0
    losses = 0
    for received, paid in sales:
        if received < 0 or paid < 0:
            raise ValueError("Sale amounts cannot be negative.")
        if received > paid:
            gains += received - paid
        else:
            losses += paid - received

    net_gain = round(gains - losses, 2)
    taxable_gain = round(max(0, net_gain - CGT_ALLOWANCE), 2)
    band_left = max(0, BASIC_RATE_BAND - taxable_income)
    basic_part = round(min(taxable_gain, band_left), 2)
    higher_part = round(taxable_gain - basic_part, 2)
    if net_gain <= 0:
        outcome = "no gain"
    elif taxable_gain == 0:
        outcome = "within allowance"
    elif higher_part == 0:
        outcome = "basic rate"
    elif basic_part == 0:
        outcome = "higher rate"
    else:
        outcome = "both rates"

    return {
        "gains": round(gains, 2),
        "losses": round(losses, 2),
        "net_gain": net_gain,
        "taxable_gain": taxable_gain,
        "basic_part": basic_part,
        "higher_part": higher_part,
        "tax": round((basic_part * CGT_BASIC_RATE
                      + higher_part * CGT_HIGHER_RATE) / 100, 2),
        "allowance_left": round(
            CGT_ALLOWANCE - min(CGT_ALLOWANCE, max(0, net_gain)), 2),
        "outcome": outcome,
    }


def estimate_dividend_tax(dividends, other_income):
    """NED-06: Estimate the tax on one tax year's dividends.

    Uses the 2026 to 2027 rates for shares held outside an ISA or pension.
    Dividends count as the top part of the income, and the £500 dividend
    allowance uses up part of a tax band. The Personal Allowance falls by
    £1 for every £2 of income above £100,000. Savings interest and other
    tax reliefs are not included.

    Args:
        dividends: List of 1 to 50 dividend payments in pounds.
        other_income: Other income for the year before tax, such as wages,
            in pounds.

    Returns:
        A dictionary with the total dividends, the Personal Allowance, the
        dividends covered by it, the dividends covered by the dividend
        allowance, the tax and a list of the bands that are taxed. Each
        band is a tuple of the rate in percent and the amount in pounds.

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if len(dividends) < 1 or len(dividends) > MAX_DIVIDENDS:
        raise ValueError("Enter from 1 to 50 dividends.")
    if other_income < 0:
        raise ValueError("Other income cannot be negative.")

    total = 0
    for payment in dividends:
        if payment < 0:
            raise ValueError("Dividends cannot be negative.")
        total += payment

    income = round(other_income + total, 2)
    if income > TAPER_END:
        allowance = 0
    elif income > TAPER_START:
        allowance = PERSONAL_ALLOWANCE - (income - TAPER_START) // 2
    else:
        allowance = PERSONAL_ALLOWANCE

    covered = 0
    if other_income < allowance:
        covered = round(min(total, allowance - other_income), 2)
    untaxed = round(min(DIVIDEND_ALLOWANCE, total - covered), 2)
    left = round(total - covered - untaxed, 2)
    position = max(0, other_income - allowance) + untaxed

    tax = 0
    taxed = []
    for limit, rate in DIVIDEND_BANDS:
        part = round(min(left, max(0, limit - position)), 2)
        if part > 0:
            taxed.append((rate, part))
            tax += part * rate / 100
        position += part
        left = round(left - part, 2)

    return {
        "total": round(total, 2),
        "personal_allowance": allowance,
        "covered": covered,
        "untaxed": untaxed,
        "taxed": taxed,
        "tax": round(tax, 2),
    }


def project_retirement_income(age, retirement_age, savings,
                              monthly_contribution, annual_rate,
                              target_income, state_pension):
    """NED-07: Project the income from savings and the State Pension.

    Savings grow until retirement. Each year after that, the State Pension
    is paid from age 67 and savings are used for the rest of the target
    income, until age 90. Every amount is in today's money, so annual_rate
    is the growth above inflation. Tax is not included.

    Args:
        age: Age now in whole years, from 18.
        retirement_age: Age when work stops, above age and up to 75.
        savings: Amount saved so far, in pounds.
        monthly_contribution: Amount added each month until retirement, in
            pounds.
        annual_rate: Expected yearly growth above inflation, as a
            percentage.
        target_income: Income wanted for each year of retirement, in
            pounds.
        state_pension: Expected State Pension for a year, in pounds.

    Returns:
        A dictionary with the savings at retirement, the income for each
        year as a list of (age, income) tuples, the first age when the
        income is below the target (None if there is none) and the savings
        left at 90.

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if age < MIN_AGE or age >= retirement_age:
        raise ValueError(
            "Your age must be 18 or more and below your retirement age.")
    if retirement_age > MAX_RETIREMENT_AGE:
        raise ValueError("Retirement age cannot be above 75.")
    if target_income <= 0 or state_pension < 0:
        raise ValueError("Enter a target income above 0 and a State Pension "
                         "of 0 or more.")

    pot = project_growth(savings, monthly_contribution, annual_rate,
                         retirement_age - age)["final_value"]
    left = pot
    incomes = []
    short_from = None
    for year_age in range(retirement_age, PLAN_TO_AGE):
        pension = 0
        if year_age >= STATE_PENSION_AGE:
            pension = state_pension
        drawn = round(max(0, target_income - pension), 2)
        if left < drawn:
            drawn = left
            if short_from is None:
                short_from = year_age
        incomes.append((year_age, round(pension + drawn, 2)))
        left = round((left - drawn) * (1 + annual_rate / 100), 2)

    return {
        "pot": pot,
        "incomes": incomes,
        "short_from": short_from,
        "left": left,
    }


def compare_debt_and_investing(debt, debt_rate, payment, spare,
                               growth_rate, years):
    """NED-08: Compare paying off debt first with investing first.

    Both options use the same money each month. Paying off debt first adds
    the spare money to the normal payment until the debt is cleared.
    Investing first puts the spare money into investments from the start.
    Once a debt is cleared, all of the money is invested.

    Args:
        debt: Amount owed today, in pounds.
        debt_rate: Yearly interest on the debt, as a percentage.
        payment: Normal payment to the debt each month, in pounds.
        spare: Extra money left each month, in pounds.
        growth_rate: Expected yearly growth of investments, as a
            percentage.
        years: Whole number of years to compare, from 1 to 60.

    Returns:
        A dictionary with the investments less debt at the end and the
        month the debt is cleared (None if it is not) for each option, the
        difference, and the advice ("pay off debt", "invest" or "no
        difference" if it is under £1).

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if debt <= 0 or spare <= 0 or payment < 0:
        raise ValueError("Enter a debt and spare money above 0, and a "
                         "payment of 0 or more.")
    if debt_rate < 0 or debt_rate > MAX_RATE:
        raise ValueError("Debt interest must be from 0 to 100.")
    if growth_rate <= MIN_RATE or growth_rate > MAX_RATE:
        raise ValueError("Growth must be above -100 and up to 100.")
    if years < 1 or years > MAX_YEARS:
        raise ValueError("Years must be from 1 to 60.")

    monthly_interest = (1 + debt_rate / 100) ** (1 / MONTHS_PER_YEAR)
    monthly_growth = (1 + growth_rate / 100) ** (1 / MONTHS_PER_YEAR)
    worth = []
    cleared = []
    for extra in (spare, 0):
        owed = debt
        invested = 0
        cleared_month = None
        for month in range(1, years * MONTHS_PER_YEAR + 1):
            owed = round(owed * monthly_interest, 2)
            paid = min(owed, payment + extra)
            owed = round(owed - paid, 2)
            invested = invested * monthly_growth + payment + spare - paid
            if owed == 0 and cleared_month is None:
                cleared_month = month
        worth.append(round(invested - owed, 2))
        cleared.append(cleared_month)

    difference = round(worth[0] - worth[1], 2)
    if difference >= SMALL_DIFFERENCE:
        advice = "pay off debt"
    elif difference <= -SMALL_DIFFERENCE:
        advice = "invest"
    else:
        advice = "no difference"

    return {
        "debt_first": worth[0],
        "invest_first": worth[1],
        "debt_first_cleared": cleared[0],
        "invest_first_cleared": cleared[1],
        "difference": abs(difference),
        "advice": advice,
    }


def compare_lump_sum_and_drip_feed(amount, months, annual_rate, cash_rate,
                                   fall, fall_month):
    """NED-09: Compare a lump sum with monthly drip-feeding.

    The lump sum is all invested at the start. Drip-feeding invests an
    equal share of the cash left at the start of each month, and the rest
    earns interest until it is used. The market grows each month, except
    in fall_month, when it falls.

    Args:
        amount: Money to invest, in pounds.
        months: Whole number of months to drip-feed over, from 2 to 60.
        annual_rate: Expected yearly growth of the market, as a percentage.
        cash_rate: Yearly interest on the cash waiting, as a percentage.
        fall: Size of the market fall to test, from 0 to 90 percent. Use 0
            for no fall.
        fall_month: Month when the market falls, from 1 to months.

    Returns:
        A dictionary with the final value and the lowest value on the way
        for each option, the difference and which option is ahead ("lump
        sum", "drip-feeding" or "same").

    Raises:
        ValueError: If an input is outside its allowed range.
    """
    if amount <= 0:
        raise ValueError("Amount to invest must be above 0.")
    if months < MIN_DRIP_MONTHS or months > MAX_DRIP_MONTHS:
        raise ValueError("Months must be from 2 to 60.")
    if annual_rate <= MIN_RATE or annual_rate > MAX_RATE:
        raise ValueError("Annual rate must be above -100 and up to 100.")
    if cash_rate < 0 or cash_rate > MAX_RATE:
        raise ValueError("Cash interest must be from 0 to 100.")
    if fall < 0 or fall > MAX_FALL:
        raise ValueError("Market fall must be from 0 to 90.")
    if fall_month < 1 or fall_month > months:
        raise ValueError("The fall must be in one of the months.")

    monthly_growth = (1 + annual_rate / 100) ** (1 / MONTHS_PER_YEAR)
    monthly_interest = (1 + cash_rate / 100) ** (1 / MONTHS_PER_YEAR)
    lump_sum = lump_lowest = drip_lowest = cash = amount
    invested = 0
    for month in range(1, months + 1):
        payment = cash / (months - month + 1)
        invested += payment
        cash = (cash - payment) * monthly_interest
        change = monthly_growth
        if fall > 0 and month == fall_month:
            change = 1 - fall / 100
        lump_sum *= change
        invested *= change
        lump_lowest = min(lump_lowest, lump_sum)
        drip_lowest = min(drip_lowest, invested + cash)

    difference = round(lump_sum - invested, 2)
    if difference > 0:
        ahead = "lump sum"
    elif difference < 0:
        ahead = "drip-feeding"
    else:
        ahead = "same"

    return {
        "lump_sum": round(lump_sum, 2),
        "drip_feed": round(invested, 2),
        "lump_sum_lowest": round(lump_lowest, 2),
        "drip_feed_lowest": round(drip_lowest, 2),
        "difference": abs(difference),
        "ahead": ahead,
    }
