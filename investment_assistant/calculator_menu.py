"""Text menu for the investment calculators."""

from investment_assistant import menu
from investment_assistant.calculators import (
    MAX_DIVIDENDS, MAX_PLATFORMS, MAX_SALES, MAX_YEARS, MIN_PLATFORMS,
    calculate_returns, compare_debt_and_investing,
    compare_lump_sum_and_drip_feed, compare_platform_costs,
    estimate_capital_gains_tax, estimate_dividend_tax, fee_impact,
    project_growth, project_retirement_income)


def open_menu():
    """Show the investment calculators."""
    menu.run_menu("Investment calculators", [
        ("Project investment growth", show_growth),
        ("See how fees reduce returns", show_fee_impact),
        ("Calculate returns after inflation", show_returns),
        ("Compare platform costs", show_platform_costs),
        ("Estimate Capital Gains Tax", show_capital_gains_tax),
        ("Estimate dividend tax", show_dividend_tax),
        ("Project retirement income", show_retirement_income),
        ("Pay off debt or invest", show_debt_or_invest),
        ("Compare a lump sum with drip-feeding", show_lump_sum_or_drip_feed),
    ])


def show_growth():
    """NED-01: Ask for the details and show the projected growth."""
    lump_sum = menu.read_number("Lump sum today (£): ")
    monthly = menu.read_number("Monthly contribution (£): ")
    rate = menu.read_number("Expected yearly growth (%): ")
    years = menu.read_number("Number of years: ", int)
    at_start = input("Pay in at the start of each month? (y/n): ")
    result = project_growth(
        lump_sum, monthly, rate, years, at_start.strip().lower() == "y")
    print(f"\nFinal value: £{result['final_value']:,.2f}")
    print(f"Total paid in: £{result['total_paid_in']:,.2f}")
    print(f"Growth: £{result['growth']:,.2f} ({result['outcome']})")


def show_fee_impact():
    """NED-02: Ask for the details and show what the fees cost."""
    result = fee_impact(
        menu.read_number("Lump sum today (£): "),
        menu.read_number("Monthly contribution (£): "),
        menu.read_number("Expected yearly growth before fees (%): "),
        menu.read_number("Number of years: ", int),
        menu.read_number("Your yearly fee (%): "),
        menu.read_number("Yearly fee to compare (%): "))
    print(f"\nValue without fees: £{result['value_without_fees']:,.2f}")
    print(f"Value with your fee: £{result['value_with_fee']:,.2f}")
    print(f"Value with the other fee: £{result['value_with_other_fee']:,.2f}")
    print(f"Your fee costs: £{result['fee_cost']:,.2f} "
          f"({result['cost_percent']}%, {result['impact']} impact)")
    if result["cheaper_option"] == "same":
        print("Both fees are the same.")
    else:
        names = {"current": "yours", "other": "the other"}
        print(f"The cheaper fee is {names[result['cheaper_option']]}, "
              f"by £{result['saving']:,.2f}.")


def show_returns():
    """NED-03: Ask for the details and show the returns."""
    amount = menu.read_number("Amount invested (£): ")
    years = menu.read_number("Number of years held: ", int)
    if years > MAX_YEARS:
        raise ValueError("Enter values for 1 to 60 years.")
    values = [menu.read_number(f"Value at the end of year {year} (£): ")
              for year in range(1, years + 1)]
    inflation = menu.read_number("Average yearly inflation (%): ")
    result = calculate_returns(amount, values, inflation)
    print(f"\nTotal return: {result['total_return']}%")
    print(f"Yearly return: {result['annualised_return']}%")
    print(f"Yearly return after inflation: "
          f"{result['real_annualised_return']}% ({result['outcome']})")


def show_platform_costs():
    """NED-04: Ask for each platform's charges and show the cheapest."""
    balance = menu.read_number("Balance you hold (£): ")
    trades = menu.read_number("Trades you make in a year: ", int)
    count = menu.read_number("Number of platforms to compare: ", int)
    if count < MIN_PLATFORMS or count > MAX_PLATFORMS:
        raise ValueError("Compare 2 to 10 platforms.")
    platforms = []
    for number in range(1, count + 1):
        name = input(f"\nName of platform {number}: ").strip()
        platforms.append((
            name or f"Platform {number}",
            menu.read_number("Yearly percentage fee (%): "),
            menu.read_number("Flat yearly fee (£): "),
            menu.read_number("Cost of one trade (£): "),
            menu.read_number(
                "Most the percentage fee can cost a year (£, 0 for no cap): ")
        ))
    result = compare_platform_costs(balance, trades, platforms)
    print("\nYearly cost, cheapest first:")
    for name, cost in result["costs"]:
        print(f"{name}: £{cost:,.2f}")
    if result["outcome"] == "same cost":
        print("Every platform costs the same.")
    else:
        if result["outcome"] == "joint cheapest":
            print("More than one platform has the lowest cost.")
        print(f"Choosing {result['cheapest']} saves up to "
              f"£{result['saving']:,.2f} a year.")


def show_capital_gains_tax():
    """NED-05: Ask for the year's sales and show the estimated tax."""
    print("\nThis covers the tax year 6 April 2026 to 5 April 2027.")
    print("Leave out anything held in an ISA or pension.")
    count = menu.read_number("Number of sales: ", int)
    if count < 1 or count > MAX_SALES:
        raise ValueError("Enter from 1 to 20 sales.")
    sales = []
    for number in range(1, count + 1):
        sales.append((
            menu.read_number(
                f"Sale {number}: amount received after fees (£): "),
            menu.read_number(
                f"Sale {number}: amount you paid, with fees (£): ")))
    income = menu.read_number(
        "Taxable income this year, after your Personal Allowance (£): ")
    result = estimate_capital_gains_tax(sales, income)
    print(f"\nTotal gains: £{result['gains']:,.2f}")
    print(f"Total losses: £{result['losses']:,.2f}")
    if result["tax"] == 0:
        print("No Capital Gains Tax to pay.")
    else:
        print(f"Gain above the allowance: £{result['taxable_gain']:,.2f}")
        print(f"Taxed at 18%: £{result['basic_part']:,.2f}")
        print(f"Taxed at 24%: £{result['higher_part']:,.2f}")
        print(f"Estimated tax: £{result['tax']:,.2f}")
    print(f"Tax-free allowance left: £{result['allowance_left']:,.2f}")


def show_dividend_tax():
    """NED-06: Ask for the year's dividends and show the estimated tax."""
    print("\nThis covers the tax year 6 April 2026 to 5 April 2027.")
    print("Leave out dividends from an ISA or pension.")
    count = menu.read_number("Number of dividend payments: ", int)
    if count < 1 or count > MAX_DIVIDENDS:
        raise ValueError("Enter from 1 to 50 dividends.")
    dividends = [menu.read_number(f"Dividend {number} (£): ")
                 for number in range(1, count + 1)]
    income = menu.read_number(
        "Other income this year before tax, such as wages (£): ")
    result = estimate_dividend_tax(dividends, income)
    print(f"\nTotal dividends: £{result['total']:,.2f}")
    print(f"Covered by your Personal Allowance: £{result['covered']:,.2f}")
    print(f"Covered by the dividend allowance: £{result['untaxed']:,.2f}")
    for rate, amount in result["taxed"]:
        print(f"Taxed at {rate}%: £{amount:,.2f}")
    print(f"Estimated tax: £{result['tax']:,.2f}")


def show_retirement_income():
    """NED-07: Ask for the details and show the projected income."""
    print("\nUse today's prices for every amount.")
    age = menu.read_number("Your age: ", int)
    retirement_age = menu.read_number("Age you want to retire: ", int)
    savings = menu.read_number("Retirement savings so far (£): ")
    monthly = menu.read_number("Monthly contribution (£): ")
    rate = menu.read_number("Expected yearly growth above inflation (%): ")
    target = menu.read_number("Income you want each year in retirement (£): ")
    print("The full State Pension is £12,547.60 a year (2026 to 2027).")
    pension = menu.read_number("State Pension you expect for a year (£): ")
    result = project_retirement_income(
        age, retirement_age, savings, monthly, rate, target, pension)
    print(f"\nSavings at {retirement_age}: £{result['pot']:,.2f}")
    if result["short_from"] is None:
        print(f"You are saving enough for £{target:,.2f} a year until 90.")
        print(f"Savings left at 90: £{result['left']:,.2f}")
    else:
        lowest = min(income for _, income in result["incomes"])
        print("You are not saving enough. Your income falls below "
              f"£{target:,.2f} at age {result['short_from']}.")
        print(f"Your lowest yearly income would be £{lowest:,.2f}.")
    print("Tax is not included. The State Pension starts at 67 here, but it "
          "starts at 68 if you were born after 5 April 1977.")


def show_debt_or_invest():
    """NED-08: Ask for the details and show the better option."""
    result = compare_debt_and_investing(
        menu.read_number("Amount you owe (£): "),
        menu.read_number("Yearly interest on the debt (%): "),
        menu.read_number("Normal monthly payment (£): "),
        menu.read_number("Spare money each month (£): "),
        menu.read_number("Expected yearly growth of investments (%): "),
        menu.read_number("Number of years to compare: ", int))
    print("\nInvestments less debt at the end:")
    for name, option in [("Pay off debt first", "debt_first"),
                         ("Invest first", "invest_first")]:
        month = result[option + "_cleared"]
        when = f"debt cleared in month {month}" if month else "still in debt"
        print(f"{name}: £{result[option]:,.2f} ({when})")
    if result["advice"] == "no difference":
        print("Both options come out about the same.")
    else:
        print(f"Better option: {result['advice']}, "
              f"by £{result['difference']:,.2f}.")
    print("Debt interest is certain but investment growth is not.")


def show_lump_sum_or_drip_feed():
    """NED-09: Ask for the details and show the trade-off."""
    amount = menu.read_number("Amount to invest (£): ")
    months = menu.read_number("Months to drip-feed over: ", int)
    rate = menu.read_number("Expected yearly growth (%): ")
    cash_rate = menu.read_number("Yearly interest on cash waiting (%): ")
    fall = menu.read_number("Market fall to test (%, 0 for none): ")
    fall_month = 1
    if fall > 0:
        fall_month = menu.read_number("Month of the fall: ", int)
    result = compare_lump_sum_and_drip_feed(
        amount, months, rate, cash_rate, fall, fall_month)
    print(f"\nAfter {months} months:")
    print(f"Lump sum: £{result['lump_sum']:,.2f} "
          f"(lowest point £{result['lump_sum_lowest']:,.2f})")
    print(f"Drip-feeding: £{result['drip_feed']:,.2f} "
          f"(lowest point £{result['drip_feed_lowest']:,.2f})")
    if result["ahead"] == "same":
        print("Both options come out the same.")
    else:
        print(f"Ahead: {result['ahead']}, by £{result['difference']:,.2f}.")
    print("A lump sum has longer to grow. Drip-feeding loses less if the "
          "market falls early.")
